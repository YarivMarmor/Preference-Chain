import sys
from pathlib import Path
import tkinter as tk
import pytest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from run_app import App, auto_scale

def test_auto_scale():
    assert auto_scale(300,200)==.75
    assert auto_scale(850,550)==1.
    assert auto_scale(4000,3000)==2.

def test_display_preserves_reference_calculation(monkeypatch,tmp_path):
    try:app=App()
    except tk.TclError:pytest.skip('Graphical display unavailable')
    try:
        app.update();app.geometry('500x350');app.update()
        app.display_size.set('75%');app.apply_scale();app.update()
        assert app.scale==.75
        assert app.viewport.xview()[1]<1
        assert app.viewport.yview()[1]<1
        before=[t.get('1.0','end') for t in app.inputs]
        monkeypatch.setattr('run_app.messagebox.showerror',lambda *a,**k:pytest.fail(str(a)))
        app.calc()
        assert app.result['distance']==pytest.approx(.31250561891173007)
        assert app.result['cosine']==pytest.approx(.5555555555555556)
        result=app.result
        app.display_size.set('200%');app.apply_scale();app.update()
        assert app.scale==2.
        assert app.result is result
        assert before==[t.get('1.0','end') for t in app.inputs]
        assert app.viewport.xview()[1]<1
        assert app.viewport.yview()[1]<1
        app.fit_display();app.update()
        assert app.display_size.get()=='Auto'
        assert app.scale==.75
        output=tmp_path/'result.csv'
        monkeypatch.setattr('run_app.filedialog.asksaveasfilename',lambda **kw:str(output))
        app.save()
        assert 'distance' in output.read_text(encoding='utf-8-sig')
    finally:app.destroy()
