# BalRocki veebilehe eelvaade

Staatiline veebileht eesti, inglise ja vene keeles. Avalehel on interaktiivne teenusevalik ning kerimisega juhitav 3D-projektikarussell.

## Kohalik eelvaade

Vajalik on Python 3.8 või uuem.

```bash
python3 build.py
python3 -m http.server 8000 --directory dist
```

Ava brauseris [localhost:8000](http://localhost:8000).

- Lehtede struktuur ja navigeerimine on failis `build.py`.
- Tekstid, tõlked ja projektifaktid on failis `content.py`.
- Stiilid, JavaScript, fotod ja fondid asuvad kaustas `assets/`.
- Ehituse käigus kopeeritavad juurfailid asuvad kaustas `static/`.

## Netlify

Impordi GitHubi repo Netlifysse. Fail `netlify.toml` määrab ehituskäsuks `python3 build.py` ja avaldatavaks kaustaks `dist`. Seo avaldamine haruga `main`.

Eelvaate päringuvorm koostab e-kirja mustandi. Veebilehel on eelvaate jaoks otsingumootorite indekseerimise märge `noindex`.
