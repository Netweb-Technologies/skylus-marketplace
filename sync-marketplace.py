#!/usr/bin/env python3

import argparse
import base64
import html
import json
import re
import subprocess
from pathlib import Path

# ==================================================
# CONFIGURATION
# ==================================================

ROOT = Path(__file__).resolve().parent
WORKSPACES = ROOT / "workspaces"

REGISTRY = "harbor.local"
PROJECT = "skylus-workspaces"
PREFIX = f"{REGISTRY}/{PROJECT}/"

VERSION = "1.19.x"
DEFAULT_TAG = "1.19.0"

REPORT_FILE = ROOT / "marketplace-sync-report.json"

parser = argparse.ArgumentParser()

mode = parser.add_mutually_exclusive_group()
mode.add_argument("--dry-run", action="store_true")
mode.add_argument("--apply", action="store_true")

parser.add_argument("--enable", action="store_true")
parser.add_argument("--latest-patch", action="store_true")

args = parser.parse_args()

APPLY = args.apply

# ==================================================
# APPLICATION METADATA
# ==================================================

APPS = {}

def app(slug, name, categories, description,
        cores=4, memory=8192, gpu=0):

    APPS[slug] = {
        "friendly_name": name,
        "categories": categories,
        "description": description,
        "cores": cores,
        "memory": memory,
        "gpu_count": gpu,
        "require_gpu": gpu > 0,
    }

# ==================================================
# AI / MACHINE LEARNING
# ==================================================

app(
    "ai-foundation", "AI Foundation",
    ["AI Tool", "Development"],
    "Integrated environment for AI development, machine learning and experimentation.",
    8, 16384
)

app(
    "deep-learning", "Deep Learning Studio",
    ["AI Tool", "Data Science"],
    "Deep learning development environment for neural network training and experimentation.",
    8, 32768
)

app(
    "generative-ai", "Generative AI Studio",
    ["AI Tool", "Development"],
    "Development environment for generative AI applications, model experimentation and inference.",
    8, 32768
)

app(
    "jupyter-gpu", "Jupyter GPU",
    ["AI Tool", "Data Science", "Development"],
    "Interactive notebook environment for scientific computing, machine learning and GPU-enabled experimentation.",
    8, 16384
)

app(
    "jupyter", "Jupyter",
    ["Data Science", "Development"],
    "Interactive notebooks for programming, scientific computing and data analysis."
)

# ==================================================
# QUANTUM COMPUTING
# ==================================================

app(
    "qiskit", "Qiskit",
    ["Quantum Computing", "Development"],
    "Quantum computing development environment for designing quantum circuits, simulation and algorithm research.",
    4, 8192
)

app(
    "pennylane", "PennyLane",
    ["Quantum Computing", "AI Tool"],
    "Quantum machine learning and differentiable quantum programming environment.",
    4, 8192
)

app(
    "cirq", "Cirq",
    ["Quantum Computing", "Development"],
    "Quantum circuit design, simulation and quantum algorithm development environment.",
    4, 8192
)

app(
    "cuda-q", "NVIDIA CUDA-Q",
    ["Quantum Computing", "HPC"],
    "Hybrid quantum-classical programming and simulation environment.",
    8, 16384
)

app(
    "qutip", "QuTiP",
    ["Quantum Computing", "HPC"],
    "Numerical simulation of quantum systems and quantum dynamics.",
    4, 8192
)

# ==================================================
# HPC
# ==================================================

app(
    "gromacs-academic", "GROMACS Academic",
    ["HPC", "Life Sciences"],
    "Molecular dynamics simulation environment for academic research, biomolecular modelling and scientific computing.",
    8, 16384
)

app(
    "gromacs", "GROMACS",
    ["HPC", "Life Sciences"],
    "High-performance molecular dynamics simulation and biomolecular research environment.",
    8, 16384
)

app(
    "hpc-developer", "HPC Developer Studio",
    ["HPC", "Development"],
    "High-performance computing development environment for parallel programming and scientific applications.",
    8, 16384
)

app(
    "openfoam", "OpenFOAM",
    ["HPC", "Engineering"],
    "Computational fluid dynamics environment for fluid flow, heat transfer and engineering simulation.",
    8, 16384
)

app(
    "paraview", "ParaView",
    ["HPC", "Engineering", "Graphics"],
    "Scientific visualization and analysis of large simulation datasets.",
    4, 8192
)

# ==================================================
# ARTCRAFT
# ==================================================

craft_apps = [
    ("photocraft", "PhotoCraft", "Graphics",
     "Digital image editing, layered graphics and creative image workflows."),

    ("vectorcraft", "VectorCraft", "Graphics",
     "Vector graphics creation, illustration and scalable visual design."),

    ("filmcraft", "FilmCraft", "Multimedia",
     "Video editing and film production workspace."),

    ("lightcraft", "LightCraft", "Graphics",
     "Photography editing and image adjustment workspace."),

    ("pdfcraft", "PdfCraft", "Productivity",
     "PDF document creation, editing and document workflows."),

    ("effectcraft", "EffectCraft", "Multimedia",
     "Visual effects and digital compositing workspace."),

    ("anicraft", "AniCraft", "Graphics",
     "Digital animation and motion design workspace."),

    ("designcraft", "DesignCraft", "Graphics",
     "Visual design and creative publishing workspace."),

    ("figcraft", "FigCraft", "Graphics",
     "User interface design and digital prototyping workspace."),

    ("texturecraft", "TextureCraft", "Graphics",
     "Texture creation and editing for digital graphics workflows."),

    ("materialcraft", "MaterialCraft", "Graphics",
     "Digital material authoring for 3D creative workflows."),

    ("soundcraft", "SoundCraft", "Multimedia",
     "Audio editing and sound production workspace."),

    ("wordcraft", "WordCraft", "Productivity",
     "Document authoring and text editing workspace."),

    ("deckcraft", "DeckCraft", "Productivity",
     "Presentation creation and visual storytelling workspace."),

    ("cadcraft", "CADCraft", "Engineering",
     "Computer-aided design and technical modelling workspace."),

    ("gridcraft", "GridCraft", "Productivity",
     "Spreadsheet editing and structured data workflows."),

    ("craft-anything", "Craft Anything", "Development",
     "Creative application development and experimentation workspace."),

    ("artcraft-studio", "ArtCraft Studio", "AI Tool",
     "AI-assisted creative design and content generation workspace."),
]

for slug, name, category, description in craft_apps:
    app(slug, name, [category], description)

# ==================================================
# ENGINEERING / CAD
# ==================================================

app(
    "freecad", "FreeCAD",
    ["Engineering", "Graphics"],
    "Parametric 3D CAD modelling for mechanical engineering and product design."
)

app(
    "salome", "SALOME",
    ["Engineering", "HPC"],
    "Engineering geometry preparation, meshing and numerical simulation platform.",
    8, 16384
)

app(
    "calculix", "CalculiX",
    ["Engineering", "HPC"],
    "Finite element analysis for structural, mechanical and thermal simulations.",
    8, 8192
)

app(
    "gmsh", "Gmsh",
    ["Engineering", "HPC"],
    "Open-source 2D and 3D finite element mesh generation, CAD geometry preparation and post-processing."
)

app(
    "su2", "SU2",
    ["Engineering", "HPC"],
    "Computational fluid dynamics and aerodynamic design optimization.",
    8, 16384
)

app(
    "openmodelica", "OpenModelica",
    ["Engineering", "HPC"],
    "Model-based simulation of industrial and cyber-physical systems."
)

app(
    "code-aster", "Code_Aster",
    ["Engineering", "HPC"],
    "Advanced structural mechanics and finite element simulation.",
    8, 16384
)

app(
    "elmer", "Elmer FEM",
    ["Engineering", "HPC"],
    "Multiphysics finite element simulation environment.",
    8, 16384
)

# ==================================================
# CREATIVE / MULTIMEDIA
# ==================================================

app(
    "krita", "Krita",
    ["Graphics"],
    "Professional digital painting, illustration and concept art application."
)

app(
    "kdenlive", "Kdenlive",
    ["Multimedia"],
    "Non-linear video editing and multimedia production.",
    8, 16384
)

app(
    "natron", "Natron",
    ["Graphics", "Multimedia"],
    "Node-based visual effects and digital compositing.",
    8, 16384
)

app(
    "godot", "Godot Engine",
    ["Development", "Graphics"],
    "Game development and interactive 2D and 3D application creation."
)

# ==================================================
# ROBOTICS
# ==================================================

app(
    "ros2", "ROS 2",
    ["Robotics", "Development"],
    "Robot software development and integration environment.",
    8, 16384
)

app(
    "gazebo", "Gazebo",
    ["Robotics", "Engineering"],
    "Robotics, sensor and physics simulation platform.",
    8, 16384
)

app(
    "rviz", "RViz",
    ["Robotics", "Graphics"],
    "Robot visualization and sensor data inspection."
)

app(
    "webots", "Webots",
    ["Robotics", "Engineering"],
    "Robot modelling, simulation and development.",
    8, 16384
)

app(
    "mujoco", "MuJoCo",
    ["Robotics", "AI Tool"],
    "Physics simulation for robotics, reinforcement learning and control research.",
    4, 8192
)

app(
    "carla", "CARLA",
    ["Robotics", "Engineering"],
    "Autonomous vehicle and driving simulation.",
    8, 32768, 1
)

# ==================================================
# LIFE SCIENCES
# ==================================================

life_apps = [
    ("3d-slicer", "3D Slicer",
     "Medical image visualization, segmentation and research."),

    ("imagej", "ImageJ",
     "Scientific image processing and quantitative image analysis."),

    ("fiji", "Fiji",
     "Biological image processing with an integrated scientific plugin collection."),

    ("napari", "napari",
     "Multidimensional scientific image visualization and analysis."),

    ("pymol", "PyMOL",
     "Molecular structure visualization and structural biology research."),

    ("chimerax", "ChimeraX",
     "Molecular structure visualization and analysis."),

    ("autodock-vina", "AutoDock Vina",
     "Molecular docking and computational drug discovery research."),

    ("openmm", "OpenMM",
     "Molecular dynamics simulation and computational chemistry."),

    ("cellprofiler", "CellProfiler",
     "Automated biological image measurement and analysis."),

    ("igv", "IGV",
     "Interactive genomic data visualization."),

    ("itksnap", "ITK-SNAP",
     "Medical and scientific image segmentation."),

    ("galaxy", "Galaxy",
     "Bioinformatics data analysis and computational workflows."),
]

for slug, name, description in life_apps:
    app(slug, name, ["Life Sciences"], description)

# ==================================================
# GIS / REMOTE SENSING
# ==================================================

gis_apps = [
    ("qgis", "QGIS",
     "Geospatial analysis, cartography and geographic information systems."),

    ("grass-gis", "GRASS GIS",
     "Raster and vector geospatial data processing and spatial modelling."),

    ("saga-gis", "SAGA GIS",
     "Automated geoscientific analysis and terrain modelling."),

    ("esa-snap", "ESA SNAP",
     "Satellite imagery and remote sensing data processing."),

    ("orfeo-toolbox", "Orfeo ToolBox",
     "Remote sensing and satellite image processing."),

    ("opendronemap", "OpenDroneMap",
     "Drone imagery processing, photogrammetry and 3D reconstruction."),

    ("cesiumjs", "CesiumJS",
     "Interactive 3D geospatial visualization development."),

    ("geoserver", "GeoServer",
     "Geospatial data publication and mapping services."),
]

for slug, name, description in gis_apps:
    app(slug, name, ["Geospatial"], description)

# ==================================================
# DATA SCIENCE
# ==================================================

data_apps = [
    ("rstudio", "RStudio",
     "Statistical programming, research and data analysis using R."),

    ("knime", "KNIME",
     "Visual data analytics and machine learning workflows."),

    ("orange", "Orange Data Mining",
     "Visual machine learning and interactive data exploration."),

    ("octave", "GNU Octave",
     "Numerical computation and mathematical modelling."),

    ("scilab", "Scilab",
     "Scientific computing, mathematics and engineering analysis."),

    ("julia", "Julia",
     "High-performance numerical and scientific programming."),

    ("weka", "Weka",
     "Machine learning experimentation and data mining."),

    ("zeppelin", "Apache Zeppelin",
     "Interactive notebook-based data analytics."),

    ("superset", "Apache Superset",
     "Data visualization and business intelligence."),

    ("metabase", "Metabase",
     "Business analytics, data exploration and dashboards."),
]

for slug, name, description in data_apps:
    app(slug, name, ["Data Science"], description)

# ==================================================
# ELECTRONICS / SEMICONDUCTOR
# ==================================================

eda_apps = [
    ("kicad", "KiCad",
     "Electronic schematic capture, PCB layout and circuit design."),

    ("openroad", "OpenROAD",
     "Digital integrated circuit physical design automation."),

    ("openlane", "OpenLane",
     "Automated ASIC design and RTL-to-GDS workflows."),

    ("klayout", "KLayout",
     "Integrated circuit layout viewing, editing and verification."),

    ("xschem", "Xschem",
     "Electronic circuit schematic capture and design."),

    ("ngspice", "Ngspice",
     "Analog and mixed-signal circuit simulation."),

    ("verilator", "Verilator",
     "Verilog and SystemVerilog hardware simulation."),

    ("yosys", "Yosys",
     "RTL synthesis and digital hardware design."),

    ("gtkwave", "GTKWave",
     "Digital waveform visualization and hardware debugging."),

    ("magic-vlsi", "Magic VLSI",
     "Integrated circuit layout design and verification."),

    ("logisim-evolution", "Logisim Evolution",
     "Digital logic design, simulation and education."),
]

for slug, name, description in eda_apps:
    categories = ["Electronics"]

    if slug != "kicad":
        categories.append("Semiconductor")

    app(slug, name, categories, description, 4, 8192)

# ==================================================
# SECURITY / DIGITAL FORENSICS
# ==================================================

security_apps = [
    ("wireshark", "Wireshark",
     "Network protocol analysis and packet capture inspection."),

    ("autopsy", "Autopsy",
     "Digital forensic investigation and evidence analysis."),

    ("ghidra", "Ghidra",
     "Software reverse engineering and binary analysis."),

    ("owasp-zap", "OWASP ZAP",
     "Authorized web application security testing."),

    ("cyberchef", "CyberChef",
     "Data transformation, decoding and security analysis."),

    ("velociraptor", "Velociraptor",
     "Endpoint visibility and digital forensic investigations."),

    ("yara", "YARA",
     "Pattern-based file classification and malware identification research."),

    ("volatility3", "Volatility 3",
     "Memory forensics and digital evidence analysis."),

    ("remnux", "REMnux",
     "Isolated malware analysis and reverse engineering environment."),
]

for slug, name, description in security_apps:
    app(slug, name, ["Security"], description, 4, 8192)

# ==================================================
# EXTERNAL COMMAND HELPERS
# ==================================================

def docker(*command, timeout=120):
    return subprocess.check_output(
        ["sudo", "-n", "docker", *command],
        stderr=subprocess.PIPE,
        timeout=timeout,
    )

def docker_json(*command, timeout=120):
    return json.loads(
        docker(*command, timeout=timeout)
    )

def repository(image):
    return image.strip().rsplit(":", 1)[0]

def tag_of(image):
    return image.rsplit(":", 1)[1]

def valid_tag(tag):
    return bool(re.fullmatch(r"1\.19\.\d+", tag))

def tag_sort(tag):
    return tuple(map(int, tag.split(".")))

# ==================================================
# REGISTRY AND LOCAL IMAGE VALIDATION
# ==================================================


def validate_image(image):

    local = docker_json("image", "inspect", image)[0]

    architecture = local["Architecture"]
    operating_system = local["Os"]

    if architecture not in ("amd64", "arm64"):
        raise RuntimeError(
            f"Unsupported architecture: {architecture}"
        )

    if operating_system != "linux":
        raise RuntimeError(
            f"Unsupported OS: {operating_system}"
        )

    repo = repository(image)

    # Get the exact registry manifest and digest.
    remote = docker_json(
        "buildx", "imagetools", "inspect",
        image,
        "--format", "{{json .Manifest}}"
    )

    remote_index_digest = remote.get("digest")

    remote_digests = set()

    if remote_index_digest:
        remote_digests.add(remote_index_digest)

    platform_digest = None

    # Resolve OCI indexes and Docker manifest lists.
    # Ignore BuildKit attestation manifests.
    if "manifests" in remote:

        matches = [
            item for item in remote["manifests"]
            if item.get("platform", {}).get("os") == "linux"
            and item.get("platform", {}).get("architecture")
            == architecture
            and item.get("annotations", {}).get(
                "vnd.docker.reference.type"
            ) != "attestation-manifest"
        ]

        if len(matches) != 1:
            raise RuntimeError(
                f"Expected one Linux {architecture} manifest, "
                f"found {len(matches)}"
            )

        platform_digest = matches[0]["digest"]

        remote_digests.add(platform_digest)

        manifest = docker_json(
            "buildx", "imagetools", "inspect",
            f"{repo}@{platform_digest}",
            "--raw"
        )

    else:

        manifest = docker_json(
            "buildx", "imagetools", "inspect",
            image,
            "--raw"
        )

    config_digest = manifest.get("config", {}).get("digest")

    if config_digest:
        remote_digests.add(config_digest)

    # Docker classic and containerd image stores can
    # expose different types of image identifiers.
    local_digests = set()

    if local.get("Id"):
        local_digests.add(local["Id"])

    descriptor = local.get("Descriptor") or {}

    if descriptor.get("digest"):
        local_digests.add(descriptor["digest"])

    # Include repository-specific manifest digests.
    for reference in local.get("RepoDigests") or []:

        if "@" not in reference:
            continue

        reference_repo, digest = reference.rsplit("@", 1)

        if reference_repo == repo:
            local_digests.add(digest)

    matched = local_digests.intersection(remote_digests)

    if not matched:
        raise RuntimeError(
            "Image digest mismatch. "
            f"Local: {sorted(local_digests)}; "
            f"Remote: {sorted(remote_digests)}"
        )

    size_bytes = int(local.get("Size") or 0)

    if size_bytes <= 0:
        raise RuntimeError("Invalid local image size")

    print(
        f"[DIGEST MATCH] {sorted(matched)[0]}",
        flush=True
    )

    return {
        "architecture": architecture,
        "size_mb": max(
            1, (size_bytes + 999999) // 1000000
        ),
        "id": local["Id"],
        "registry_digest": remote_index_digest,
        "platform_digest": platform_digest,
        "config_digest": config_digest,
    }


# ==================================================
# APPLICATION ICON EXTRACTION
# ==================================================

ICON_EXTRACTOR = r'''
import base64
import json
import re
import sys
from pathlib import Path

slug = sys.argv[1]

def normalize(value):
    return re.sub(r"[^a-z0-9]", "", value.lower())

target = normalize(slug)

names = {target}
paths = []

for root in [
    Path("/usr/share/applications"),
    Path("/usr/local/share/applications"),
    Path("/home/kasm-default-profile/Desktop"),
]:
    if not root.exists():
        continue

    for desktop in root.glob("*.desktop"):
        try:
            content = desktop.read_text(errors="replace")

            fields = dict(
                line.split("=", 1)
                for line in content.splitlines()
                if "=" in line
            )

            identity = normalize(
                desktop.stem + fields.get("Name", "")
            )

            if target not in identity:
                continue

            icon = fields.get("Icon", "").strip()

            if not icon:
                continue

            if icon.startswith("/"):
                paths.append(Path(icon))
            else:
                names.add(normalize(icon))

        except Exception:
            continue

for root in [
    Path("/usr/share/icons"),
    Path("/usr/share/pixmaps"),
    Path("/usr/local/share/icons"),
]:
    if not root.exists():
        continue

    for file in root.rglob("*"):

        if file.suffix.lower() not in (".png", ".svg"):
            continue

        stem = normalize(file.stem)

        if stem in names or (
            len(target) >= 5 and stem.endswith(target)
        ):
            paths.append(file)

def score(path):
    size = 0

    for component in path.parts:
        match = re.fullmatch(r"(\d+)x(\d+)", component)
        if match:
            size = int(match.group(1))

    return (
        path.suffix.lower() == ".svg",
        min(size, 512),
    )

for file in sorted(set(paths), key=score, reverse=True):
    try:
        if not file.is_file():
            continue

        suffix = file.suffix.lower()

        if suffix not in (".png", ".svg"):
            continue

        data = file.read_bytes()

        if not data or len(data) > 5 * 1024 * 1024:
            continue

        if suffix == ".png":
            if not data.startswith(b"\x89PNG\r\n\x1a\n"):
                continue

        print(json.dumps({
            "extension": suffix,
            "data": base64.b64encode(data).decode(),
            "source": str(file),
        }))
        break

    except Exception:
        continue
else:
    sys.exit(1)
'''

def extract_icon(image, slug):

    result = docker(
        "run", "--rm",
        "--network", "none",
        "--read-only",
        "--cap-drop", "ALL",
        "--security-opt", "no-new-privileges",
        "--entrypoint", "/usr/bin/python3",
        image,
        "-c", ICON_EXTRACTOR, slug,
        timeout=90,
    )

    data = json.loads(result)

    return (
        data["extension"],
        base64.b64decode(data["data"], validate=True),
        data["source"],
    )

# ==================================================
# FALLBACK ICON GENERATION
# ==================================================

COLORS = {
    "AI Tool": "#7c3aed",
    "Quantum Computing": "#4338ca",
    "HPC": "#0369a1",
    "Engineering": "#475569",
    "Graphics": "#db2777",
    "Multimedia": "#dc2626",
    "Productivity": "#2563eb",
    "Robotics": "#0f766e",
    "Life Sciences": "#15803d",
    "Geospatial": "#0891b2",
    "Data Science": "#0284c7",
    "Electronics": "#b45309",
    "Semiconductor": "#a16207",
    "Security": "#334155",
    "Development": "#4f46e5",
}

def fallback_icon(metadata):

    name = metadata["friendly_name"]
    category = metadata["categories"][0]

    words = re.findall(r"[A-Za-z0-9]+", name)

    if len(words) > 1:
        letters = "".join(w[0] for w in words[:3])
    else:
        letters = name[:2]

    letters = html.escape(letters.upper())
    color = COLORS.get(category, "#475569")

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg"
width="256" height="256" viewBox="0 0 256 256">
<rect width="256" height="256" rx="48" fill="{color}"/>
<rect x="16" y="16" width="224" height="224" rx="36"
fill="none" stroke="#ffffff" stroke-opacity=".25"
stroke-width="3"/>
<text x="128" y="151" text-anchor="middle"
font-family="Arial,sans-serif" font-size="78"
font-weight="bold" fill="#ffffff">{letters}</text>
</svg>
'''

    return ".svg", svg.encode(), "generated-placeholder"

# ==================================================
# EXISTING MARKETPLACE INDEX
# ==================================================

existing = {}

for path in sorted(WORKSPACES.glob("*/workspace.json")):

    data = json.loads(path.read_text())

    for compat in data.get("compatibility", []):

        image = compat.get("image", "").strip()

        if not image:
            continue

        repo = repository(image)

        existing.setdefault(repo, [])

        if path not in existing[repo]:
            existing[repo].append(path)

# ==================================================
# DISCOVER CURRENT LOCAL IMAGES
# ==================================================

output = docker(
    "images",
    "--format",
    "{{.Repository}}:{{.Tag}}",
).decode()

candidates = {}

for image in sorted(set(output.splitlines())):

    if not image.startswith(PREFIX):
        continue

    slug = repository(image).removeprefix(PREFIX)
    tag = tag_of(image)

    if slug == "core" or slug.startswith("core-"):
        continue

    if not valid_tag(tag):
        continue

    candidates.setdefault(slug, []).append(tag)

# ==================================================
# SYNCHRONIZATION
# ==================================================

report = {
    "mode": "apply" if APPLY else "dry-run",
    "created": [],
    "updated": [],
    "existing": [],
    "failed": [],
    "unknown": [],
    "fallback_icons": [],
    "changed_paths": [],
}

def write_json(path, data):
    temporary = path.with_suffix(".json.tmp")
    temporary.write_text(
        json.dumps(data, indent=2, ensure_ascii=False) + "\n"
    )
    temporary.replace(path)

for slug, tags in sorted(candidates.items()):

    repo = PREFIX + slug

    print(f"\n========== {slug} ==========", flush=True)

    paths = existing.get(repo, [])

    if len(paths) > 1:
        report["failed"].append({
            "application": slug,
            "reason": "Multiple existing marketplace mappings",
        })
        continue

    path = paths[0] if paths else None
    current = None

    if path:
        current = json.loads(path.read_text())

        if any(
            item.get("version", "").startswith("1.19")
            for item in current.get("compatibility", [])
        ):
            print("[EXISTING] Preserving current definition")
            report["existing"].append(slug)
            continue

    if not current and slug not in APPS:
        print("[REVIEW] Application metadata not configured")
        report["unknown"].append(slug)
        continue

    verified = {}

    for tag in sorted(set(tags), key=tag_sort):

        image = f"{repo}:{tag}"

        try:
            verified[tag] = validate_image(image)
            print(f"[VERIFIED] {image}", flush=True)

        except Exception as exc:
            print(f"[NOT VERIFIED] {image}: {exc}")
            report["failed"].append({
                "application": slug,
                "image": image,
                "reason": str(exc),
            })

    if not verified:
        continue

    if args.latest_patch:
        selected = max(verified, key=tag_sort)

    elif DEFAULT_TAG in verified:
        selected = DEFAULT_TAG

    else:
        print("[SKIP] Default tag unavailable")
        continue

    image = f"{repo}:{selected}"
    info = verified[selected]

    architecture = [info["architecture"]]

    available_tags = [
        tag for tag in sorted(verified, key=tag_sort)
        if verified[tag]["architecture"]
        == info["architecture"]
    ]

    compatibility = {
        "version": VERSION,
        "image": image,
        "uncompressed_size_mb": info["size_mb"],
        "available_tags": available_tags,
    }

    # Preserve existing historical workspace definitions.
    if current:

        if set(current.get("architecture", [])) != set(architecture):
            report["failed"].append({
                "application": slug,
                "reason": "Existing architecture differs; review required",
            })
            continue

        current.setdefault(
            "compatibility", []
        ).append(compatibility)

        print(f"[UPDATE] {path.parent.name}")

        report["updated"].append(slug)

        if APPLY:
            write_json(path, current)
            report["changed_paths"].append(
                str(path.relative_to(ROOT))
            )

        continue

    # Create new marketplace definition.
    metadata = APPS[slug].copy()

    directory = WORKSPACES / metadata["friendly_name"]
    path = directory / "workspace.json"

    # Never overwrite a manually created workspace.
    if directory.exists():
        print("[SKIP] Existing workspace directory")
        report["failed"].append({
            "application": slug,
            "reason": "Destination directory already exists",
        })
        continue

    icon_source = "pending"
    icon_data = None
    extension = ".svg"

    if APPLY:
        try:
            extension, icon_data, icon_source = extract_icon(
                image, slug
            )

            print(f"[ICON] {icon_source}")

        except Exception:
            extension, icon_data, icon_source = fallback_icon(
                metadata
            )

            report["fallback_icons"].append(slug)

            print("[ICON] Generated placeholder; review required")

    icon_filename = slug + extension

    metadata.update({
        "image_src": icon_filename,
        "cpu_allocation_method": "Inherit",
        "docker_registry": f"https://{REGISTRY}/",
        "enabled": args.enable,
        "image_type": "Container",
        "architecture": architecture,
        "compatibility": [compatibility],
    })

    if not args.enable:
        metadata["notes"] = (
            "Pending workspace launch and functional validation."
        )

    print(f"[NEW] {metadata['friendly_name']}")
    print(f"      Image: {image}")
    print(f"      Architecture: {architecture}")
    print(f"      Size: {info['size_mb']} MB")
    print(f"      Tags: {available_tags}")

    report["created"].append({
        "application": slug,
        "image": image,
        "directory": str(directory.relative_to(ROOT)),
        "icon_source": icon_source,
    })

    if APPLY:

        directory.mkdir(parents=True)

        icon_path = directory / icon_filename
        icon_path.write_bytes(icon_data)

        write_json(path, metadata)

        report["changed_paths"].extend([
            str(path.relative_to(ROOT)),
            str(icon_path.relative_to(ROOT)),
        ])

# ==================================================
# FINAL REPORT
# ==================================================

write_json(REPORT_FILE, report)

print("\n========================================")
print("SKYLUS MARKETPLACE SYNC SUMMARY")
print("========================================")
print(f"Mode          : {report['mode']}")
print(f"New entries   : {len(report['created'])}")
print(f"Updated       : {len(report['updated'])}")
print(f"Existing      : {len(report['existing'])}")
print(f"Check failures: {len(report['failed'])}")
print(f"Unknown apps  : {len(report['unknown'])}")
print(f"Fallback icons: {len(report['fallback_icons'])}")
print(f"Report        : {REPORT_FILE}")
print("========================================")

if report["unknown"]:
    print("\nApplications requiring metadata:")

    for slug in report["unknown"]:
        print(f"  {slug}")

if report["fallback_icons"]:
    print("\nApplications requiring official icons:")

    for slug in report["fallback_icons"]:
        print(f"  {slug}")
