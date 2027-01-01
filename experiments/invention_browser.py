"""Test both packaged views in desktop and phone layouts."""
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

checks="""
<script>
const ensure=ok=>{if(!ok)throw Error('circuit lab check failed')};
ensure(el('score').textContent==='15 / 15');
ensure(el('gates').children.length===11);
for(let m=1;m<=15;m++){
 el('results').children[m-1].click();
 ensure(el('answer').textContent.includes('Food available'));
 ensure(run(m).d===(data.key>>>(2*m)&3));
}
el('gates').lastChild.click();
ensure(el('score').textContent!=='15 / 15');
el('reset').click();
ensure(el('score').textContent==='15 / 15');
ensure(document.documentElement.scrollWidth<=window.innerWidth);
document.body.setAttribute('data-passed','yes');
</script>
"""
with TemporaryDirectory() as tmp:
    page=Path(tmp)/"test.html"
    page.write_text(Path("circuit-lab.html").read_text().replace("</body>",checks+"</body>"))
    for width in (1100,390):
        result=subprocess.check_output(["google-chrome","--headless","--disable-gpu",
                "--no-sandbox","--no-first-run","--user-data-dir="+tmp+"/profile",
                "--window-size=%d,920"%width,"--dump-dom",page.as_uri()],text=True,timeout=45)
        assert '<body data-passed="yes">' in result
    script=Path(__file__).with_name("frontier_browser.py").read_text()
    page=Path(tmp)/"replay.py"
    page.write_text(script.replace("2048 / 4096","8192 / 16384"))
    subprocess.run(["python3",str(page)],check=True)
