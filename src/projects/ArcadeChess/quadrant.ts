import {
    AmbientLight, DirectionalLight, InstancedMesh, type Material, Mesh,
    NeutralToneMapping, PerspectiveCamera, Scene, WebGLRenderer
} from "three";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { MeshoptDecoder } from "three/addons/libs/meshopt_decoder.module.js";
import model from "./quadrant.glb?url";

// The board is centred at the origin, with 100 mm to a unit. Positive Z
// points towards the pieces. The Wi-Fi module is on the underside.
const views = {
    Front: [0, 0, 4],
    Back: [0, 0, -4],
    Square: [0.4, 0.4, 0.85],
    Multiplexers: [0.205, -0.211, -1.21],
    Amplifier: [0.404, -0.306, -0.34],
    ATmega: [0.246, -0.2, -0.59],
    ESP32: [-0.87, 0.63, -0.65]
};
export type View = keyof typeof views;

export async function inspect(canvas: HTMLCanvasElement, onView: (view: View) => void) {
    const context = canvas.getContext("webgl2", { alpha: true, antialias: true });
    if (!context) throw new Error("WebGL unavailable");

    const loader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
    const { scene: board } = await loader.loadAsync(model);
    const components = board.getObjectByName("Components");
    if (!components) throw new Error("Missing PCB assembly");

    const renderer = new WebGLRenderer({ canvas, context, alpha: true, antialias: true });
    renderer.setPixelRatio(Math.min(Math.max(devicePixelRatio, 1.5), 2));
    renderer.toneMapping = NeutralToneMapping;
    const scene = new Scene();
    const camera = new PerspectiveCamera(32, 1, 0.02, 20);
    const controls = new OrbitControls(camera, canvas);
    controls.minDistance = 0.14;
    controls.maxDistance = 7;
    controls.zoomToCursor = true;
    controls.rotateSpeed = 0.65;

    // Undo glTF's Y-up conversion to align the presets with the CAD coordinates.
    board.rotation.x = Math.PI / 2;
    scene.add(board);
    const key = new DirectionalLight(0xfff7ee, 1.7);
    key.position.set(-2, 3, 4);
    const fill = new DirectionalLight(0xedf7ff, 1.95);
    fill.position.set(2, 3, -4);
    scene.add(new AmbientLight(0xffffff, 1.85), key, fill);

    function lookAt(view: View) {
        const [x, y, z] = views[view];
        controls.target.set(x, y, 0);
        camera.position.set(x, y - Math.abs(z) * 0.2, z);
        controls.update();
        onView(view);
    }

    // Nothing moves until a reader interacts with the PCB.
    function draw() {
        // Keep the thin copper and solder layers distinct at both ends of the zoom range.
        camera.near = controls.getDistance() * 0.05;
        camera.updateProjectionMatrix();
        renderer.render(scene, camera);
    }

    const setPartsVisible = (visible: boolean) => {
        components.visible = visible;
        draw();
    };

    function resize() {
        const { clientWidth: width, clientHeight: height } = canvas;
        if (!width || !height) return;
        renderer.setSize(width, height, false);
        camera.aspect = width / height;
        draw();
    }

    lookAt("Front");
    const observer = new ResizeObserver(resize);
    observer.observe(canvas);
    controls.addEventListener("change", draw);

    function zoom(factor: number) {
        camera.position.sub(controls.target).multiplyScalar(factor).add(controls.target);
        controls.update();
    }

    function keydown(event: KeyboardEvent) {
        switch (event.key) {
            case "ArrowLeft": controls.rotateLeft(0.18); break;
            case "ArrowRight": controls.rotateLeft(-0.18); break;
            case "ArrowUp": controls.rotateUp(0.18); break;
            case "ArrowDown": controls.rotateUp(-0.18); break;
            case "+": case "=": zoom(0.8); break;
            case "-": zoom(1.25); break;
            case "Home": lookAt("Front"); break;
            default: return;
        }
        event.preventDefault();
    }
    canvas.addEventListener("keydown", keydown);

    function dispose() {
        observer.disconnect();
        canvas.removeEventListener("keydown", keydown);
        controls.removeEventListener("change", draw);
        controls.dispose();
        const materials = new Set<Material>();
        board.traverse((object) => {
            if (object instanceof Mesh) {
                object.geometry.dispose();
                if (object instanceof InstancedMesh) object.dispose();
                for (const material of [object.material].flat()) materials.add(material);
            }
        });
        for (const material of materials) material.dispose();
        renderer.dispose();
    }

    return { lookAt, zoom, setPartsVisible, dispose };
}
