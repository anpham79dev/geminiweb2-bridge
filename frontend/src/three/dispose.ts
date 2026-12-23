import * as THREE from 'three'

export function eachMaterial(root: THREE.Object3D, action: (material: THREE.MeshStandardMaterial) => void) {
  root.traverse((node) => {
    if (node instanceof THREE.Mesh) [node.material].flat().forEach(action)
  })
}

/** Frees the GPU memory of a model that was removed from the scene. */
export function disposeModel(root: THREE.Object3D) {
  root.traverse((node) => {
    if (node instanceof THREE.Mesh) node.geometry.dispose()
  })
  eachMaterial(root, (material) => {
    for (const value of Object.values(material)) if (value instanceof THREE.Texture) value.dispose()
    material.dispose()
  })
}
