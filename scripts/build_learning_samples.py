"""Build, verify or preview the original learning sample drawings in examples/."""
import argparse
import json
import tempfile
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
from luomu_cad.learning_samples import SAMPLES, build, canonical
from luomu_cad.qa import audit_dxf

INDEX = 'learning-samples.json'


def _text(path):
    return Path(path).read_text(encoding='utf-8').replace('\r\n', '\n')


def check(directory):
    """Regenerate into a temporary folder and compare with the committed files."""
    directory = Path(directory)
    with tempfile.TemporaryDirectory(prefix='luomu-learning-') as temporary:
        build(temporary)
        names = [name for name, _ in SAMPLES] + [INDEX]
        compare = lambda name: (canonical if name.endswith('.dxf') else _text)
        stale = [name for name in names if not (directory / name).is_file()
                 or compare(name)(directory / name) != compare(name)(Path(temporary) / name)]
    audits = {name: audit_dxf(directory / name)['checks_status'] for name, _ in SAMPLES if (directory / name).is_file()}
    return {'ok': not stale and all(v == 'PASS' for v in audits.values()), 'stale': stale, 'audits': audits}


def preview(directory):
    """Plot the saved A3 sheets using paper lineweights and native text paths."""
    import ezdxf
    import matplotlib

    matplotlib.use('Agg')

    from ezdxf import bbox
    from ezdxf.addons.drawing import Frontend, RenderContext
    from ezdxf.addons.drawing.config import Configuration
    from ezdxf.addons.drawing.matplotlib import MatplotlibBackend
    from ezdxf.addons.drawing.properties import LayoutProperties
    from ezdxf.npshapes import to_matplotlib_path
    from matplotlib import pyplot as plt
    from matplotlib.patches import PathPatch

    class SheetBackend(MatplotlibBackend):
        def draw_filled_paths(self, paths, properties):
            entity = self.current_entity
            if entity is not None and entity.dxftype() in {'TEXT', 'MTEXT'}:
                # Font outlines carry their own winding, including holes in CJK glyphs.
                path = to_matplotlib_path(paths)
                self.ax.add_patch(PathPatch(path, color=properties.color, linewidth=0, zorder=self._get_z()))
            else:
                super().draw_filled_paths(paths, properties)

    directory.mkdir(parents=True, exist_ok=True)
    config = Configuration(lineweight_scaling=72 / 25.4, min_lineweight=0.42)
    paths = []
    for name, _ in SAMPLES:
        model = ezdxf.readfile(ROOT / 'examples' / name).modelspace()
        frames = model.query("LWPOLYLINE[layer=='图框-细']")
        bounds = max((bbox.extents([entity]) for entity in frames), key=lambda b: b.size.x * b.size.y)
        fig = plt.figure(figsize=(420 / 25.4, 297 / 25.4), dpi=145)
        try:
            ax = fig.add_axes((0, 0, 1, 1))
            colors = LayoutProperties.from_layout(model)
            colors.set_colors('#ffffff', '#152028')
            frontend = Frontend(RenderContext(model.doc), SheetBackend(ax, adjust_figure=False), config)
            frontend.draw_layout(model, layout_properties=colors)
            mx, my = bounds.size.x / 100, bounds.size.y / 100
            ax.set_xlim(bounds.extmin.x - mx, bounds.extmax.x + mx)
            ax.set_ylim(bounds.extmin.y - my, bounds.extmax.y + my)
            ax.set_aspect('equal', adjustable='box')
            output = (directory / name).with_suffix('.png')
            fig.savefig(output, facecolor='white')
            paths.append(str(output.resolve()))
        finally:
            plt.close(fig)
    return paths


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('operation', choices=['build', 'check', 'preview'])
    parser.add_argument('--output', type=Path, default=ROOT / 'examples',
                        help='build: DXF/JSON folder (default examples/); preview: PNG folder')
    args = parser.parse_args()
    if args.operation == 'build':
        index = build(args.output)
        result = {'ok': True, 'samples': [s['file'] for s in index['samples']], 'output': str(args.output)}
    elif args.operation == 'check':
        result = check(ROOT / 'examples')
    else:
        result = {'ok': True, 'previews': preview(args.output)}
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result['ok'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
