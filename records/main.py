"""Starts Patient Management Software in its own window. Run `python main.py --browser` to use a browser instead."""
import os, sys, threading
from waitress.server import create_server
from app import create

def folders():
    home = os.path.expanduser('~')
    data = os.environ.get('PMS_DATA') or os.path.join(os.environ.get('LOCALAPPDATA') or os.path.join(home, '.local', 'share'), 'Patient Management Software')
    return data, os.environ.get('PMS_BACKUPS') or os.path.join(home, 'Documents', 'Patient Management Software backups')

def main():
    app = create(*folders())
    server = create_server(app, host='127.0.0.1', port=int(os.environ.get('PMS_PORT', 0)), threads=4)
    url = f'http://127.0.0.1:{server.effective_port}/'
    if '--browser' in sys.argv:
        print('Open', url, flush=True); server.run(); return
    threading.Thread(target=server.run, daemon=True).start()
    import webview
    webview.settings['ALLOW_DOWNLOADS'] = True
    webview.create_window('Patient Management Software', url, width=1280, height=860, min_size=(420, 560), confirm_close=False)
    webview.start(private_mode=True)
    app.sessions.clear()
    if app.vault.ready(): app.vault.log('Closed'); app.do_backup()

if __name__ == '__main__': main()
