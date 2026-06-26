# Fix Static Files Loading (404s)

## Steps:
- [ ] 1. Edit `autosalon/settings.py`: Change `DEBUG = False` to `DEBUG = True`
- [ ] 2. Stop the current server (Ctrl+C in the running terminal)
- [x ] 3. Restart server: `py -3.10-64 manage.py runserver`
- [ ] 4. Refresh http://127.0.0.1:8000/ and check no 404s for CSS/JS in browser console
