import * as THREE from 'three'
import { OrbitControls } from 'three/addons/controls/OrbitControls.js'
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js'
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js'
import { disposeModel, eachMaterial } from './dispose'

const BACKGROUND = '#d9dde3'
const VIEW_DIRECTION = new THREE.Vector3(-0.75, 0.6, 1).normalize()

/** Viewer for one GLB file: orbit camera, room lighting and floor grid. */
export class ModelStage {
  private readonly scene = new THREE.Scene()
  private readonly camera = new THREE.PerspectiveCamera(35, 1, 0.01, 1000)
  private readonly renderer = new THREE.WebGLRenderer({ antialias: true })
  private readonly controls: OrbitControls
  private readonly observer: ResizeObserver
  private readonly loader = new GLTFLoader()
  private model: THREE.Object3D | null = null
  private grid: THREE.GridHelper | null = null
  private wireframe = false
  private loadId = 0

  constructor(private readonly host: HTMLElement) {
    this.scene.background = new THREE.Color(BACKGROUND)
    this.scene.environment = this.createEnvironment()
    this.renderer.setPixelRatio(Math.min(devicePixelRatio, 2))
    host.append(this.renderer.domElement)
    this.controls = new OrbitControls(this.camera, this.renderer.domElement)
    this.observer = new ResizeObserver(() => this.resize())
    this.observer.observe(host)
    this.renderer.setAnimationLoop(() => this.render())
  }

  async load(url: string) {
    const id = ++this.loadId
    const gltf = await this.loader.loadAsync(url)
    // The user picked another model while this one was loading
    if (id !== this.loadId) return disposeModel(gltf.scene)
    this.clear()
    this.show(gltf.scene)
  }

  setWireframe(enabled: boolean) {
    this.wireframe = enabled
    if (this.model) eachMaterial(this.model, (material) => (material.wireframe = enabled))
  }

  dispose() {
    this.loadId++
    this.observer.disconnect()
    this.renderer.setAnimationLoop(null)
    this.controls.dispose()
    this.clear()
    this.scene.environment?.dispose()
    this.renderer.dispose()
    this.renderer.domElement.remove()
  }

  private show(model: THREE.Object3D) {
    this.model = model
    this.scene.add(model)
    const box = new THREE.Box3().setFromObject(model)
    const size = Math.max(box.getSize(new THREE.Vector3()).length(), 0.001)
    this.addGrid(size * 2, box.min.y)
    this.frame(box.getCenter(new THREE.Vector3()), size)
    this.setWireframe(this.wireframe)
  }

  private addGrid(size: number, height: number) {
    this.grid = new THREE.GridHelper(size, 20, '#9aa3af', '#c3c9d1')
    this.grid.position.y = height
    this.scene.add(this.grid)
  }

  private frame(center: THREE.Vector3, size: number) {
    this.camera.near = size / 100
    this.camera.far = size * 100
    this.camera.position.copy(center).addScaledVector(VIEW_DIRECTION, size * 1.9)
    this.camera.updateProjectionMatrix()
    this.controls.target.copy(center)
  }

  private clear() {
    if (this.model) {
      this.scene.remove(this.model)
      disposeModel(this.model)
      this.model = null
    }
    if (this.grid) {
      this.scene.remove(this.grid)
      this.grid.dispose()
      this.grid = null
    }
  }

  private createEnvironment() {
    const generator = new THREE.PMREMGenerator(this.renderer)
    const texture = generator.fromScene(new RoomEnvironment(), 0.04).texture
    generator.dispose()
    return texture
  }

  private resize() {
    const { clientWidth, clientHeight } = this.host
    if (!clientWidth || !clientHeight) return
    this.renderer.setSize(clientWidth, clientHeight)
    this.camera.aspect = clientWidth / clientHeight
    this.camera.updateProjectionMatrix()
  }

  private render() {
    this.controls.update()
    this.renderer.render(this.scene, this.camera)
  }
}
