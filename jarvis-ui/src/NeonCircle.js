import React from 'react';
import { Canvas } from '@react-three/fiber';

export default function NeonCircle() {
  // Render nothing inside Canvas if no children
  return (
    <Canvas style={{ position: 'absolute', top: 0, left: 0, zIndex: 0 }} />
  );
}
