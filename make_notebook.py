"""Create CSNO_kaggle.ipynb: a self-contained notebook (the code is embedded) that runs all experiments and builds the paper."""
import base64, io, json, tarfile

FILES = ["bench.py", "core.py", "baselines.py", "newalgos.py", "variants.py", "run.py", "run2.py", "analyze.py", "docx_utils.py",
         "interpret.py", "build_paper.py", "README.md", "requirements.txt", "ORIGINAL_REFERENCES.txt", "csno_pkg/csno.py", "csno_pkg/CSNO.m", "csno_pkg/demo_CSNO.m"]
buf = io.BytesIO()
with tarfile.open(fileobj=buf, mode="w:gz") as t:
    for f in FILES:
        t.add(f)
b64 = base64.b64encode(buf.getvalue()).decode()
chunks = "\n".join(b64[i:i + 100] for i in range(0, len(b64), 100))


def md(s): return dict(cell_type="markdown", metadata={}, source=s)
def code(s): return dict(cell_type="code", metadata={}, execution_count=None, outputs=[], source=s)


cells = [
 md("# Cone Snail Optimizer (CSNO): full reproduction\n\n"
    "This notebook is self-contained: it unpacks the code, runs every experiment of the paper and builds the Word file.\n\n"
    "**Before running:** in the right-hand panel turn **Internet On** (needed to install the CEC2017 package), then use **Save Version > Save & Run All (Commit)** "
    "so that the run continues in the background. With `RUNS = 30` the whole notebook takes roughly 4 to 6 hours on Kaggle's 4 CPU cores. "
    "Set `RUNS = 3` first for a quick test (about 20 to 30 minutes).\n\n"
    "All runs are seeded, so the numbers are identical from one execution to the next."),
 code("RUNS = 30        # runs per problem (30 in the paper; use 3 for a quick test)\n"
      "RUN_D30 = True   # CEC2017 with D = 30 (the longest part)\n"
      "import os\n"
      "NPROC = os.cpu_count() or 2\n"
      "os.environ['CSNO_RUNS'] = str(RUNS)\n"
      "print('processes:', NPROC, '| runs:', RUNS)"),
 code("!pip -q install git+https://github.com/tilleyd/cec2017-py python-docx 2>&1 | tail -2\n"
      "!which pandoc > /dev/null || (apt-get -qq update > /dev/null && apt-get -qq install -y pandoc > /dev/null)\n"
      "!pandoc --version | head -1"),
 code("import base64, io, tarfile, os\n"
      "WORK = '/kaggle/working/csno' if os.path.isdir('/kaggle/working') else os.path.abspath('csno_run')\n"
      "os.makedirs(WORK, exist_ok=True)\n"
      "BUNDLE = '''\n" + chunks + "\n'''\n"
      "tarfile.open(fileobj=io.BytesIO(base64.b64decode(BUNDLE.replace('\\n', ''))), mode='r:gz').extractall(WORK)\n"
      "os.chdir(WORK); print(sorted(os.listdir('.')))"),
 md("## 1. Quick demonstration of the standalone optimizer"),
 code("!python3 csno_pkg/csno.py"),
 md("## 2. Main experiments: classical functions, engineering problems, CEC2017 (D = 10)"),
 code("!python3 run.py classical $NPROC | tail -1\n!python3 run.py eng $NPROC | tail -1\n!python3 run.py cec $NPROC | tail -1"),
 md("## 3. Ablation, sensitivity and population size (D = 10)"),
 code("!python3 run2.py abl $NPROC | tail -1\n!python3 run2.py sens $NPROC | tail -1\n!python3 run2.py n100 $NPROC | tail -1"),
 md("## 4. CEC2017 with D = 30"),
 code("if RUN_D30:\n"
      "    !python3 run2.py d30 $NPROC | tail -1\n"
      "    !python3 run2.py n100d30 $NPROC | tail -1\n"
      "    !python3 run2.py lshade $NPROC | tail -1\n"
      "    !python3 run2.py lshaded30 $NPROC | tail -1\n"
      "else:\n"
      "    print('skipped: the paper cannot be built without these results')"),
 md("## 5. Build the paper (tables, figures, Word file)"),
 code("if RUN_D30:\n"
      "    !python3 build_paper.py\n"
      "    import json; print(json.dumps(json.load(open('summary_csno.json')), indent=1)[:3000])"),
 code("from IPython.display import Image, display\n"
      "import glob\n"
      "for f in sorted(glob.glob('fig/*.png')):\n"
      "    print(f); display(Image(f, width=850))"),
 md("## 6. Collect the outputs\n\nThe archive appears under **Output** (`CSNO_outputs.zip`): the Word paper, figures, raw results and code."),
 code("import shutil, os\n"
      "out = '/kaggle/working/CSNO_outputs' if os.path.isdir('/kaggle/working') else os.path.abspath('../CSNO_outputs')\n"
      "shutil.make_archive(out, 'zip', WORK); print(out + '.zip', round(os.path.getsize(out + '.zip') / 1e6, 1), 'MB')"),
]
nb = dict(cells=cells, metadata=dict(kernelspec=dict(display_name="Python 3", language="python", name="python3"), language_info=dict(name="python")), nbformat=4, nbformat_minor=5)
json.dump(nb, open("CSNO_kaggle.ipynb", "w"), indent=1)
print("CSNO_kaggle.ipynb", len(b64) // 1000, "kB embedded")
