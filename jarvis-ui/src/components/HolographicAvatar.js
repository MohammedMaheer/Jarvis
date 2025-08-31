import React from 'react';
import { Canvas } from '@react-three/fiber';
import { OrbitControls, Stars } from '@react-three/drei';

function Avatar() {
  return (
    <mesh>
      <sphereGeometry args={[1, 32, 32]} />
      <meshStandardMaterial color="#00ffe7" emissive="#00ffe7" emissiveIntensity={0.7} transparent opacity={0.5} />
    </mesh>
  );
}

export default function HolographicAvatar() {
  return (
    <div style={{ position: 'absolute', top: 40, right: 40, width: 300, height: 300, zIndex: 2 }}>
      <Canvas camera={{ position: [0, 0, 4] }}>
        <ambientLight intensity={0.7} />
        <pointLight position={[10, 10, 10]} />
        <Stars radius={10} depth={50} count={500} factor={4} saturation={0} fade />
        <Avatar />
        <OrbitControls enableZoom={false} autoRotate autoRotateSpeed={2} />
      </Canvas>
    </div>
  );
}
