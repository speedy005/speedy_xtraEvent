"""Load every shipped component with Enigma2 platform stubs, no real receiver I/O."""
import ast, importlib, os, sys, tempfile
from pathlib import Path
from types import ModuleType
from unittest.mock import MagicMock, patch
sys.dont_write_bytecode=True
root=Path("usr/lib/enigma2/python").resolve()
sys.path.insert(0,str(root))
components=sorted((root/"Components").glob("*/*.py"))
assert len(components)==21
prefix="Plugins.Extensions.speedy_xtraEvent."
def module(name):
    return sys.modules.setdefault(name,ModuleType(name))
for file in components:
    for node in ast.parse(file.read_bytes()).body:
        if not isinstance(node,ast.ImportFrom):
            continue
        name=node.module or ""
        if name.split(".")[0] not in ("Components","enigma","skin") or "speedy" in name:
            continue
        for item in node.names:
            attr=item.name
            if attr in ("Renderer","Converter","VariableText","VariableValue","Pixmap"):
                obj=type(attr,(),{})
            elif attr=="cached":
                obj=lambda f:f
            else:
                obj=MagicMock()
            setattr(module(name),attr,obj)
module("enigma").getDesktop=MagicMock()
module(prefix+"speedy_xtraEventMain").clean_movie_filename=str
with tempfile.TemporaryDirectory() as work, patch("requests.sessions.Session.request",side_effect=AssertionError("network")):
    cfg=module("Components.config").config.plugins.speedy_xtraEvent
    cfg.loc.value=work
    cfg.logFiles.value=False
    helper=importlib.import_module(prefix+"compat")
    helper.log=MagicMock()
    title=importlib.import_module(prefix+"speedy_xtraTitleHelper")
    raw="Die Rückkehr (2010)"
    clean=title.clean_search_title(raw)
    assert clean=="Die Rückkehr",clean
    for sample in ("der hannes teil 1","Der Hannes Teil 2","Der Hannes Teil II","Der Hannes Teil 12","Der Hannes Teil 1 (2026)","Der Hannes Teil 1 von 2"):
        assert helper.cache_title(sample)==sample.replace("(","").replace(")","")
        assert title.smart_title(title.clean_search_title(sample)).casefold()==sample.split(" (")[0].casefold()
    for sample in ("Spiderman I","Spiderman 1","Spiderman II","Spiderman 2","Spiderman III","Spiderman 3","Spiderman IV"):
        assert sample==helper.cache_title(sample)==title.clean_search_title(sample)==title.smart_title(title.clean_search_title(sample))
        assert "Spiderman" not in helper.cache_names(sample,"Spiderman")
    for file in components:
        name=".".join(file.relative_to(root).with_suffix("").parts)
        comp=importlib.import_module(name)
        if file.stem=="speedy_xtraEventGenre":
            assert callable(comp.getGenreStringSub)
        else:
            assert isinstance(getattr(comp,file.stem),type)
        if file.stem in ("speedy_xtraPoster","speedy_xtraBackdrop","speedy_xtraLogo"):
            kind=file.stem.split("xtra")[-1].lower()
            provider=comp._Provider()
            assert provider._clean_title(raw)==clean
            path=getattr(provider,"_"+kind+"_path")(clean)
            assert Path(path)==Path(work)/helper.NAME/kind/(clean+(".png" if kind=="logo" else ".jpg"))
            Path(path).parent.mkdir(exist_ok=True,parents=True)
            Path(path).write_bytes(b"existing")
            getattr(provider,"_download_"+kind)(clean,path,"2010",{})
            assert Path(path).read_bytes()==b"existing"
        print(name,"OK")
