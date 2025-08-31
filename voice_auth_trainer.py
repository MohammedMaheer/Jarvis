"""
voice_auth_trainer.py

Train and store a user's voiceprint for authentication in JARVIS.
- Records voice samples
- Extracts MFCC features
- Saves features to disk for later authentication
"""
import os
import numpy as np
import sounddevice as sd
import librosa
import pickle

VOICE_DB = "voice_auth_db.pkl"
SAMPLE_RATE = 16000
DURATION = 4  # seconds
N_SAMPLES = 5


def record_voice_sample():
    print("Speak clearly into the mic...")
    audio = sd.rec(int(SAMPLE_RATE * DURATION), samplerate=SAMPLE_RATE, channels=1, dtype='float32')
    sd.wait()
    return np.squeeze(audio)


def extract_features(audio):
    mfcc = librosa.feature.mfcc(y=audio, sr=SAMPLE_RATE, n_mfcc=13)
    return np.mean(mfcc, axis=1)


def list_users():
    if not os.path.exists(VOICE_DB):
        print("No voice database found.")
        return []
    with open(VOICE_DB, 'rb') as f:
        db = pickle.load(f)
    print("Registered users:")
    for user in db:
        print(f"- {user}")
    return list(db.keys())


def delete_user(user_name):
    if not os.path.exists(VOICE_DB):
        print("No voice database found.")
        return
    with open(VOICE_DB, 'rb') as f:
        db = pickle.load(f)
    if user_name in db:
        del db[user_name]
        with open(VOICE_DB, 'wb') as f:
            pickle.dump(db, f)
        print(f"Deleted voiceprint for '{user_name}'.")
    else:
        print(f"No voiceprint found for '{user_name}'.")


def set_threshold(user_name, threshold):
    if not os.path.exists(VOICE_DB):
        print("No voice database found.")
        return
    with open(VOICE_DB, 'rb') as f:
        db = pickle.load(f)
    if user_name in db:
        if isinstance(db[user_name], dict):
            db[user_name]['threshold'] = threshold
        else:
            db[user_name] = {'features': db[user_name], 'threshold': threshold}
        with open(VOICE_DB, 'wb') as f:
            pickle.dump(db, f)
        print(f"Set threshold for '{user_name}' to {threshold}.")
    else:
        print(f"No voiceprint found for '{user_name}'.")


def get_threshold(user_name):
    if not os.path.exists(VOICE_DB):
        return 60
    with open(VOICE_DB, 'rb') as f:
        db = pickle.load(f)
    if user_name in db:
        entry = db[user_name]
        if isinstance(entry, dict) and 'threshold' in entry:
            return entry['threshold']
    return 60


def train_voice(user_name):
    print(f"Training voice for user: {user_name}")
    features = []
    for i in range(N_SAMPLES):
        print(f"Sample {i+1}/{N_SAMPLES}")
        audio = record_voice_sample()
        feats = extract_features(audio)
        features.append(feats)
    features = np.array(features)
    db = {}
    if os.path.exists(VOICE_DB):
        with open(VOICE_DB, 'rb') as f:
            db = pickle.load(f)
    db[user_name] = {'features': features, 'threshold': 60}
    with open(VOICE_DB, 'wb') as f:
        pickle.dump(db, f)
    print(f"Voiceprint for '{user_name}' stored.")


def authenticate_voice(user_name):
    print(f"Authenticating voice for user: {user_name}")
    if not os.path.exists(VOICE_DB):
        print("No voice database found. Please train first.")
        return False
    with open(VOICE_DB, 'rb') as f:
        db = pickle.load(f)
    if user_name not in db:
        print(f"No voiceprint found for '{user_name}'.")
        return False
    entry = db[user_name]
    ref_features = entry['features'] if isinstance(entry, dict) else entry
    threshold = entry['threshold'] if isinstance(entry, dict) and 'threshold' in entry else 60
    print("Please speak for authentication...")
    audio = record_voice_sample()
    feats = extract_features(audio)
    dists = np.linalg.norm(ref_features - feats, axis=1)
    score = np.mean(dists)
    print(f"Voice match score: {score:.2f} (threshold: {threshold})")
    if score < threshold:
        print("✅ Voice authentication successful!")
        return True
    else:
        print("❌ Voice authentication failed.")
        return False


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Train or authenticate voice for JARVIS.")
    parser.add_argument("mode", choices=["train", "auth", "list", "delete", "set-threshold"], help="Mode: train, auth, list, delete, set-threshold")
    parser.add_argument("user", nargs="?", help="User name")
    parser.add_argument("--threshold", type=float, help="Threshold for authentication")
    args = parser.parse_args()
    if args.mode == "train" and args.user:
        train_voice(args.user)
    elif args.mode == "auth" and args.user:
        authenticate_voice(args.user)
    elif args.mode == "list":
        list_users()
    elif args.mode == "delete" and args.user:
        delete_user(args.user)
    elif args.mode == "set-threshold" and args.user and args.threshold is not None:
        set_threshold(args.user, args.threshold)
    else:
        print("Invalid arguments. Usage:")
        print("  python voice_auth_trainer.py train <user>")
        print("  python voice_auth_trainer.py auth <user>")
        print("  python voice_auth_trainer.py list")
        print("  python voice_auth_trainer.py delete <user>")
        print("  python voice_auth_trainer.py set-threshold <user> --threshold <value>")
