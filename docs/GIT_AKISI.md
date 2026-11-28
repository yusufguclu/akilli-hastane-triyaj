# Git & GitHub Çalışma Akışı (Adım Adım)

> Ekipte kimse GitHub'ı takım halinde kullanmadı; bu belge en baştan anlatır.
> Komutlar Windows PowerShell içindir (Git Bash'te de aynı çalışır).

## Temel kavramlar (1 dakikada)

| Kavram | Anlamı |
|---|---|
| **Repo (depo)** | Projenin tüm dosyaları + tüm değişiklik geçmişi |
| **Commit** | "Şu anki halini kaydet" — bir fotoğraf. Her commit'in bir mesajı ve yazarı olur |
| **Branch (dal)** | Projenin kendi kopyan gibi bir çalışma hattı. Kendi dalında ne yaparsan yap `main`'i bozmazsın |
| **`main`** | Herkesin ortak, çalışan ana hattı. **Doğrudan yazılmaz** |
| **Push** | Bilgisayarındaki commit'leri GitHub'a gönder |
| **Pull** | GitHub'daki yenilikleri bilgisayarına al |
| **Pull Request (PR)** | "Benim dalımı `main`'e alır mısınız?" isteği. Rol 1 inceler, onaylar, birleştirir (merge) |

## A. Bir kerelik kurulum

1. Git'i kur: <https://git-scm.com/download/win>
2. Kimliğini tanıt (commit'lerde bu isim görünür — **GitHub hesabındaki e-postayla aynı olsun**, yoksa katkıların sayılmaz):

```powershell
git config --global user.name "Adın Soyadın"
git config --global user.email "github-hesabindaki@eposta.com"
```

3. Rol 1'in gönderdiği davet e-postasını kabul et (GitHub → repo daveti).
4. Repoyu bilgisayarına indir:

```powershell
git clone <REPO_ADRESI>
cd <REPO_KLASORU>
```

5. Python ortamını kur (README'deki "Kurulum" bölümü).

## B. Her çalışmaya başlarken

```powershell
git switch main
git pull
git switch -c rol3/bfs
```

- Dal ismi: `rolN/konu` — örn. `rol3/bfs`, `rol9/uyelik-fonksiyonlari`, `rol2/hastane-haritasi`
- Dal zaten varsa `-c` olmadan: `git switch rol3/bfs`

## C. Çalışırken (sık sık!)

```powershell
git status
git add src/search/bilgisiz.py tests/test_bilgisiz.py
git commit -m "BFS: open_list ve closed_list ile temel arama eklendi"
git push -u origin rol3/bfs
```

- `git status` neyin değiştiğini gösterir. `git add` ile **sadece kendi dosyalarını** ekle.
- İlk push'ta `-u origin <dal>` gerekir, sonrakilerde sadece `git push` yeterli.
- **Commit mesajı:** Türkçe, ne yaptığını söyleyen kısa bir cümle. "güncelleme", "asdf" gibi mesajlar yazma.
- **Küçük ve sık commit:** Bir fonksiyon bitti → commit. Hoca commit geçmişini inceliyor.

## D. İşin bitince: Pull Request aç

1. GitHub'da repo sayfasına git → üstte çıkan **"Compare & pull request"** düğmesine bas
   (ya da: Pull requests → New pull request → base: `main`, compare: `rol3/bfs`).
2. Başlık + kısa açıklama yaz: ne yaptın, nasıl test ettin.
3. **Create pull request.**
4. Rol 1 yorum yaparsa: aynı dalda düzelt → commit → push. PR kendiliğinden güncellenir.
5. Rol 1 onaylayıp **merge** edince işin `main`'e girmiş olur.

PR'ı terminalden açmak istersen (GitHub CLI kuruluysa):

```powershell
gh pr create --base main --title "BFS ve DFS eklendi" --body "Hafta 4 slayt örneğiyle test edildi."
```

## E. Rol 1 (koordinatör) için: PR inceleme ve birleştirme

1. GitHub → Pull requests → PR'ı aç → **Files changed** sekmesinde değişikliklere bak.
2. Kontrol listesi:
   - Sadece o rolün dosyaları mı değişmiş?
   - `VERI_SOZLESMELERI.md`'ye uyuyor mu? Hazır kütüphane kullanılmış mı?
   - Testler var mı, geçiyor mu? (`.venv\Scripts\python -m pytest`)
3. Sorun varsa satıra yorum yaz → **Request changes**. Yoksa **Approve** → **Merge pull request**.
4. Birleştirdikten sonra dalı silmek için GitHub'ın önerdiği **Delete branch** düğmesine basabilirsin.

## F. Çakışma (conflict) olursa

İki kişi aynı dosyanın aynı satırını değiştirdiyse Git hangisini alacağını bilemez:

```powershell
git switch rol3/bfs
git pull origin main
```

Çakışan dosyada şu işaretleri görürsün:

```
<<<<<<< HEAD
senin satırın
=======
main'deki satır
>>>>>>> main
```

Doğru hali bırak, işaretleri sil, kaydet, sonra:

```powershell
git add <dosya>
git commit -m "main ile birlestirme catismasi cozuldu"
git push
```

Emin değilsen **Rol 1'e yaz** — kimsenin kodunu silme.

## G. Altın kurallar

1. `main`'e doğrudan push yok — her şey PR ile.
2. Başkasının dosyasını değiştirme; gerekiyorsa o kişiye veya Rol 1'e söyle.
3. Çalışmaya başlamadan `git pull`.
4. Küçük, sık, anlamlı commit.
5. Şifre, token, kişisel bilgi asla commit'lenmez.
