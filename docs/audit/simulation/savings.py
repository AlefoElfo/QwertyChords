import importlib.util, sys
import os; spec = importlib.util.spec_from_file_location("sim", os.path.join(os.path.dirname(os.path.abspath(__file__)), "collision_sim.py")); sim = importlib.util.module_from_spec(spec); spec.loader.exec_module(sim)
from wordfreq import top_n_list, word_frequency
for lang in ("en","es"):
    ws=[w for w in top_n_list(lang,100000) if w.isalpha()][:50000]
    f={w:word_frequency(w,lang) for w in ws}; T=sum(f.values())
    letters=sum(len(w)*f[w] for w in ws)/T
    keys=sum(len(sim.skeleton(w,lang))*f[w] for w in ws)/T
    short=sum(f[w] for w in ws if len(w)<=4)/T
    top100=[w for w in ws][:100]; t100=sum(f[w] for w in top100)/T
    k100=sum(len(sim.skeleton(w,lang))*f[w] for w in top100)/sum(f[w] for w in top100)
    l100=sum(len(w)*f[w] for w in top100)/sum(f[w] for w in top100)
    print(f"{lang}: avg letters/token={letters:.2f} avg chord keys/token={keys:.2f} key reduction={1-keys/letters:.1%} | tokens<=4 letters={short:.1%} | top100 share={t100:.1%} letters={l100:.2f} keys={k100:.2f}")
