"""Lê de volta no Kitty Drama TV os shorts enviados: data, privacidade, público, legenda e capa. Não muda nada."""
import json, sqlite3
from estudio.youtube import DADOS, Canal
from herois_shorts_en_envio import BASE
c = Canal("en", BASE, envio=True); c.conferir()
db = sqlite3.connect(BASE / "fila.sqlite")
for ep, video, publicar, estado, recurso in db.execute("SELECT episodio,video,publicar,estado,recurso FROM envios ORDER BY episodio").fetchall():
    if not video:
        print(ep, estado, "sem vídeo"); continue
    v = c._get(DADOS + "videos", part="snippet,status,contentDetails,processingDetails", id=video)["items"][0]
    s, n, r = v["status"], v["snippet"], json.loads(recurso)["snippet"]
    leg = c._get(DADOS + "captions", part="snippet", videoId=video).get("items", [])
    ok = (s["privacyStatus"], s.get("publishAt"), s["madeForKids"], n["title"], n["description"], sorted(n.get("tags", []))) == ("private", publicar, False, r["title"], r["description"], sorted(r["tags"]))
    print(ep, video, "CERTO" if ok else "DIFERENTE", s["privacyStatus"], s.get("publishAt"), s["uploadStatus"], v["processingDetails"]["processingStatus"], v["contentDetails"]["duration"],
          "legendas:", [(x["snippet"]["language"], x["snippet"]["trackKind"], x["snippet"]["status"]) for x in leg], "capa:", sorted(n["thumbnails"]))
