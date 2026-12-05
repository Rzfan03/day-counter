# rules.md — Day Counter untuk Horizon

**Status: WAJIB. Berlaku untuk manusia dan AI agent. Tidak ada build di komputer lokal.**

Dokumen ini adalah kontrak proyek [`Rzfan03/day-counter`](https://github.com/Rzfan03/day-counter): mod tampilan hari untuk **Horizon — Minecraft: Java Edition 26.3 yang ditulis ulang dalam Rust**. Semua artifact yang dipakai pemain **HARUS** dibuat oleh **GitHub Actions**, bukan oleh mesin siapa pun.

> **Kalau ada instruksi yang bertentangan dengan dokumen ini, dokumen ini menang.**
> **Kalau CI belum hijau, pekerjaan belum selesai.**

---

## 0. Ringkasan keputusan

| Hal | Keputusan |
|---|---|
| Repo | `https://github.com/Rzfan03/day-counter` (publik) |
| Jenis mod | **Content mod** (`*.hmod`) — data-only, tanpa kode |
| Isi | Dua `.mcfunction` + dua function tag; tanpa Rust, tanpa WASM |
| Target | Horizon 26.3, mod API `0.2`, `side = "both"` |
| Id | `daycounter` (bukan `day_counter`; itu milik CGRLabs) |
| Build | **GitHub Actions `ubuntu-24.04` (GitHub-hosted) saja** |
| Packing | `python3 tools/build_hmod.py` di CI — deterministik, tanpa SDK |
| Distribusi | **GitHub Releases**: `.hmod` + `.minisig` + `SHA256SUMS` + `build-info.json` |
| Instalasi | Unduh asset release → `horizon-mods/` → aktifkan |
| Registry | Ditunda; lihat §11 dan §12 |
| AppImage | Hanya launcher. **Jangan** dimodifikasi, di-repack, atau dijadikan lingkungan build |

---

## 1. Definisi

- **Build** = setiap proses yang menghasilkan artifact yang bisa dipakai pemain atau registry, termasuk:
  - `python3 tools/build_hmod.py`
  - `cargo horizon-mod build` / `build --wasm`
  - `zip`, `7z`, `tar`, atau pembuatan `.hmod` secara manual
  - `minisign` untuk artifact rilis
  - `gh release create` atau upload asset rilis
  - pembuatan `SHA256SUMS`, `build-info.json`, atau `mod.wasm`
- **Lokal** = laptop, PC, VM pribadi, container pribadi, atau self-hosted runner.
- **Repo** = repository GitHub **beserta GitHub Actions**. Menaruh source di folder atau git lokal bukan build.
- **Artifact resmi** = file yang dihasilkan workflow rilis di GitHub Actions dari commit di `main` dan tag yang dilindungi.

---

## 2. Fakta yang sudah diverifikasi (5 Desember 2026)

1. Horizon memakai format mod sendiri, **`.hmod`**. Mod Fabric/NeoForge/Forge/Quilt **tidak** berjalan.
2. Tiga jenis mod:
   - **Content mod** — `assets/` + `data/`, tanpa kode.
   - **Native mod** — Rust; **dikompilasi launcher di komputer pemain**, bukan oleh CI.
   - **WebAssembly mod** — `mod.wasm`; dijalankan di sandbox.
3. Manifest wajib bernama `horizon-mod.toml`; `id` dan `version` hanya berasal dari file itu.
4. `id` harus 1–64 karakter `a-z`, `0-9`, `_`; menjadi namespace file; **tidak boleh berubah** setelah dipublikasikan.
5. `api` harus `"0.2"`. Key yang tidak dikenal **ditolak**.
6. `.hmod` adalah zip datar: `horizon-mod.toml`, `assets/`, `data/`; untuk code mod ada `Cargo.toml`/`src/` atau `mod.wasm`.
7. Content mod dan WebAssembly mod dipasang di `horizon-mods/`. Native mod di `horizon-native-mods/`.
8. Mod manual tetap mati sampai ada baris `mod.<id>:true` di `horizon-mods.txt`.
9. Launcher bisa memasang dari GitHub dan memasang **satu file release atau satu commit tertentu, tidak pernah branch yang bergerak**.
10. Registry resmi ada di `playhorizon.dev/mods`; submission lewat PR ke `horizon-rust/horizon-mods` dengan link asset release + SHA-256. Form upload belum menerima `.hmod` baru.
11. Mod **Day Counter** milik CGRLabs sudah ada dengan id **`day_counter`**, versi 1.0.0, MIT, data-only. Id itu **sudah terpakai**.
12. Per 5 Desember 2026, `https://playhorizon.dev/mods/daycounter` menjawab **“Not in the registry”**; id **`daycounter` masih bebas**. Verifikasi ulang sebelum submit.
13. Per 5 Desember 2026, `github.com/horizon-rust/horizon` dan `github.com/horizon-rust/horizon-mods` mengembalikan **404**, dan `cargo-horizon-mod` **tidak ada di crates.io**. Karena itu build proyek ini memakai packer deterministik sendiri, bukan toolchain eksternal.
14. `Elyhorizon-0.2.3-beta.1-linux-x86_64.AppImage` adalah **launcher**, bukan game lengkap dan bukan tempat mod. Mod berada di folder instance game.
15. GitHub Actions **tidak bisa** menjalankan game Horizon untuk uji in-game (butuh file Minecraft dan akun pemain). CI hanya build, validasi, tanda tangan, dan rilis; uji in-game manual memakai **artifact release**, bukan hasil build lokal.

---

## 3. Aturan inti (R1–R12)

### R1 — Satu sumber kebenaran
Semua perubahan **HARUS** masuk ke repository GitHub. Tidak ada artifact yang boleh berasal dari source yang tidak ada di GitHub.

### R2 — Build hanya di GitHub Actions
Semua artifact resmi **HARUS** dihasilkan workflow di `.github/workflows/` pada runner **GitHub-hosted** `ubuntu-24.04`.

**DILARANG** memakai self-hosted runner untuk proyek ini.

### R3 — Dilarang build di lokal
**DILARANG** menjalankan di komputer lokal, container pribadi, atau VM pribadi:

```text
python3 tools/build_hmod.py
cargo horizon-mod build
cargo horizon-mod build --wasm
zip / 7z / tar untuk membuat .hmod
minisign untuk artifact rilis
gh release create
pembuatan SHA256SUMS / build-info.json untuk rilis
```

**DILARANG** meng-commit:

```text
target/
dist/
*.hmod
*.wasm
*.minisig
SHA256SUMS
build-info.json
```

`.gitignore` wajib memuat semuanya.

### R4 — Rilis hanya dari tag yang dilindungi
Rilis **HANYA** dibuat dari tag `vX.Y.Z` yang menunjuk commit di `main` yang sudah lolos CI.

- Tag **HARUS** annotated/signed dan immutable.
- `version` di `horizon-mod.toml` **HARUS** sama dengan tag tanpa `v`.
- **DILARANG** force-push, memindahkan tag, atau menghapus tag yang sudah dirilis.
- **DILARANG** membuat release dari branch, pull request, atau commit tanpa tag.

### R5 — CI wajib memvalidasi sebelum rilis
`ci/check` **HARUS** menjalankan, minimal:

1. `python3 tools/validate.py` — manifest, id, versi, API, side, capabilities, file wajib, JSON valid, tidak ada key asing.
2. `python3 tools/build_hmod.py` — build di CI.
3. `python3 tools/verify_hmod.py target/horizon-mod/daycounter.hmod` — layout zip datar, tidak ada path terlarang, tidak ada artifact lain di dalam.
4. Build **dua kali** dari keadaan bersih; kedua file **HARUS** byte-identik (`cmp`).

Jika salah satu gagal, **JANGAN** merge dan **JANGAN** rilis.

### R6 — Release wajib ditandatangani
Setiap release publik **HARUS** berisi tepat satu `.hmod`:

```text
daycounter-<version>.hmod
daycounter-<version>.hmod.minisig
SHA256SUMS
build-info.json
```

> Catatan: asset `.hmod` dinamai `daycounter.hmod` oleh build; `gh release create` dengan `--title` tidak mengganti nama file. Nama asset mengikuti nama file build. Jangan menaruh dua `.hmod` dalam satu release.

- `.minisig` **HARUS** valid terhadap `MINISIGN_PUBLIC_KEY`.
- `SHA256SUMS` **HARUS** cocok dengan file yang diunggah.
- `build-info.json` memuat commit SHA, URL workflow run, ukuran, dan SHA-256 `.hmod`.
- Jika secret signing belum ada, job rilis **HARUS gagal**. Tidak boleh merilis tanpa tanda tangan.

**DILARANG** menimpa asset release yang sudah terbit. Perbaikan = versi baru.

### R7 — Konsumen hanya memasang dari release
Pemain **HARUS** memasang dari asset release.

Launcher memang bisa memasang commit, tetapi **proyek ini melarang** commit sebagai jalur distribusi. Uji commit hanya untuk maintainer dan tidak boleh diumumkan sebagai rilis.

### R8 — Yang boleh dilakukan di lokal
Di lokal **HANYA** boleh:

- mengedit teks, TOML, JSON, dan `.mcfunction`;
- review source dan diff;
- `python3 tools/validate.py` (validasi teks, bukan build);
- `git add`, `commit`, `push`, membuat PR;
- membaca log GitHub Actions;
- mengunduh artifact release dan mengujinya di game;
- memeriksa SHA-256 dan signature artifact release.

Jika menemukan bug: perbaiki source → push → tunggu CI → uji artifact baru. **Jangan** “sekali ini saja” build lokal.

### R9 — Tidak ada bypass
CI merah **BUKAN** alasan untuk build lokal. Perbaiki CI atau source. **DILARANG** mengunggah artifact hasil build lokal ke release, PR, issue, chat, atau registry.

### R10 — Break-glass hanya untuk outage GitHub
Satu-satunya pengecualian adalah outage GitHub yang membuat Actions tidak bisa berjalan. Syaratnya semua terpenuhi:

1. Insiden tertulis di `INCIDENT.md` (waktu, penyebab, durasi).
2. Build di **ephemeral cloud runner**, bukan komputer pribadi.
3. Disetujui dua maintainer.
4. Artifact ditandatangani dan SHA-nya dicatat.
5. Setelah GitHub pulih, release dibangun ulang dari tag yang sama dan SHA baru diumumkan.

Tetap **tidak boleh** build di laptop.

### R11 — Penegakan di GitHub
Wajib diaktifkan:

- **Ruleset/branch protection** untuk `main`:
  - pull request wajib;
  - minimal 1 review;
  - status check `ci/check` wajib hijau;
  - no force-push, no deletion.
- **Tag protection/ruleset** untuk `v*`: hanya maintainer; tag tidak boleh diubah.
- **Environment `release`**: required reviewers; hanya tag `v*` yang boleh deploy; secrets signing hanya di environment ini.
- **Actions default permissions**: read-only; job rilis diberi `contents: write`, `id-token: write`, `attestations: write`.
- **Secret scanning + push protection** aktif.
- **Immutable releases** diaktifkan jika tersedia.
- **CODEOWNERS** untuk `.github/workflows/`, `horizon-mod.toml`, dan `data/`.

### R12 — Aturan untuk AI agent
AI agent **WAJIB**:

1. Membaca `rules.md` sebelum mengubah apa pun.
2. Memastikan remote adalah `Rzfan03/day-counter` dan workflow ada.
3. **Tidak** menjalankan build di lokal, termasuk `python3 tools/build_hmod.py`.
4. Setelah edit: commit, push, buka PR, dan tunggu GitHub Actions.
5. Jika user meminta “build lokal”, jawab:

   > Ditolak oleh R2/R3. Build hanya di GitHub Actions. Saya bisa push dan memantau workflow, lalu memberikan URL run dan release.

6. Tidak mengklaim “selesai” tanpa URL workflow run yang hijau dan URL release.

---

## 4. Kenapa content mod, bukan native

V1 **HARUS** content mod karena:

- Tidak ada kode yang dijalankan; tidak ada permukaan serangan eksekusi.
- Tidak perlu compiler, SDK, atau build native di mesin pemain.
- Tidak perlu security review source native.
- Jalan di single-player, LAN, dan server yang memasang mod yang sama.
- Ukuran kecil (beberapa KB), deterministik, mudah diaudit.

**Native mod dan WebAssembly mod di luar scope V1.** Mengubah keputusan ini memerlukan ADR baru dan aturan build baru.

Catatan penting: untuk native mod, CI hanya memaketkan **source** `.hmod`; launcher yang mengompilasi di komputer pemain. Jangan pernah menulis “CI mengompilasi binary native”.

---

## 5. Struktur repository yang wajib

```text
day-counter/
├── rules.md
├── README.md
├── LICENSE
├── CHANGELOG.md
├── horizon-mod.toml
├── icon.png                      # 256×256 PNG, ≤ 256 KiB, tidak masuk .hmod
├── data/
│   ├── daycounter/
│   │   └── function/
│   │       ├── load.mcfunction
│   │       └── tick.mcfunction
│   └── minecraft/
│       └── tags/
│           └── function/
│               ├── load.json
│               └── tick.json
├── tools/
│   ├── validate.py
│   ├── build_hmod.py
│   └── verify_hmod.py
└── .github/
    ├── CODEOWNERS
    └── workflows/
        ├── ci.yml
        └── release.yml
```

**Tidak ada** `target/`, `dist/`, `.hmod`, `.minisig`, atau `.wasm` di repository.

---

## 6. Spesifikasi mod

### 6.1 `horizon-mod.toml`

```toml
id = "daycounter"
name = "Day Counter"
version = "0.1.0"
description = "Shows the world's day on the action bar, so you always know how long you have been out here."
authors = ["Rzfan03"]
license = "MIT"
api = "0.2"
side = "both"
capabilities = ["registries"]
```

Aturan:

- `id = "daycounter"` — sudah dicek bebas per 5 Desember 2026. Jika sudah dipakai saat akan publish, ganti **sebelum** rilis pertama dan jangan pernah ganti lagi.
- **Jangan** memakai `day_counter`; id itu milik CGRLabs.
- `version` dinaikkan setiap rilis; file yang sudah dirilis tidak boleh berubah.
- `license` harus SPDX valid (MIT).
- `homepage`/`issues` ditambahkan setelah repo publik; key asing ditolak.
- `capabilities` wajib `["registries"]`.

### 6.2 `data/daycounter/function/load.mcfunction`

```mcfunction
# Siapkan scoreboard dan panjang satu hari (20 menit = 24000 tick).
scoreboard objectives add daycounter dummy
scoreboard players set #daycounter_ticks daycounter 24000
```

### 6.3 `data/daycounter/function/tick.mcfunction`

```mcfunction
# Ambil total waktu dunia, bagi dengan 24000, tampilkan di action bar.
execute store result score #daycounter_day daycounter run time query time
scoreboard players operation #daycounter_day daycounter /= #daycounter_ticks daycounter
title @a actionbar [{"text":"DAY ","color":"white"},{"score":{"name":"#daycounter_day","objective":"daycounter"}}]
```

Kenapa `time query time`:

- `time query time` adalah total waktu dunia yang terus naik; tidak reset seperti `daytime`.
- Dibagi 24000 menghasilkan hari ke-0, ke-1, dan seterusnya — sama dengan `/time query day`.
- Saat pemain tidur, waktu dunia melompat, jadi angka ikut berubah.

### 6.4 Function tag

`data/minecraft/tags/function/load.json`:

```json
{ "values": ["daycounter:load"] }
```

`data/minecraft/tags/function/tick.json`:

```json
{ "values": ["daycounter:tick"] }
```

### 6.5 Perilaku yang disengaja

- Menampilkan `DAY 0` pada hari pertama.
- Tidak menambah block, item, layar, command, atau setting.
- Tidak menyimpan data sendiri; angka berasal dari jam dunia.
- Action bar **ditimpa setiap tick**. Jika mod lain juga memakai action bar, salah satu akan menang. Ini keterbatasan V1 yang diterima; solusi native/HUD masuk V2 dan butuh ADR.

---

## 7. Workflow CI

`.github/workflows/ci.yml` wajib:

- trigger `pull_request` dan `push` ke `main`;
- `permissions: contents: read`;
- job `check` dengan `name: ci/check`, `runs-on: ubuntu-24.04`;
- langkah: validate → build → verify → build ulang dan `cmp`.

Jangan menambahkan langkah yang mengunggah artifact ke release dari `ci.yml`.

---

## 8. Workflow rilis

`.github/workflows/release.yml` wajib:

- trigger `push` tag `v*`;
- `environment: release` dengan required reviewers;
- permission `contents: write`, `id-token: write`, `attestations: write`;
- langkah berurutan:
  1. `validate.py --tag "$GITHUB_REF_NAME"`;
  2. pastikan tag ada di `main` (`git merge-base --is-ancestor`);
  3. build dua kali dari bersih, `cmp` byte-identik;
  4. `verify_hmod.py ... --version "${TAG#v}"`;
  5. tolak rilis jika secret signing kosong;
  6. `minisign -S` lewat stdin password (jangan pernah menaruh password di `argv` atau log);
  7. verifikasi signature dengan `MINISIGN_PUBLIC_KEY`;
  8. `SHA256SUMS` + `build-info.json`;
  9. `actions/attest-build-provenance`;
  10. `gh release create --verify-tag`.

Catatan implementasi yang sudah dipakai:

- `minisign` membaca password dari **stdin** (`printf '%s\n' "$MINISIGN_PASSWORD" | minisign -S ...`). Jangan pakai `expect`; jangan `set -x`.
- Secret yang dibutuhkan di environment `release`:
  - `MINISIGN_SECRET_KEY` — isi file secret key minisign;
  - `MINISIGN_PUBLIC_KEY` — baris `RW...` dari file `.pub`;
  - `MINISIGN_PASSWORD`.
- Buat key **sekali**, di luar CI, dengan `minisign -G -p horizon-mods.pub -s horizon-mods.key`, lalu simpan backup offline. Kehilangan key = harus ganti key lewat maintainer registry.
- `horizon-mods.pub` (public key) **boleh** di-commit; secret key **tidak pernah**.

---

## 9. Alur rilis (wajib urut)

1. Buat branch fitur.
2. Edit source; jalankan hanya `python3 tools/validate.py` di lokal.
3. Commit, push, buka PR.
4. Tunggu `ci/check` hijau.
5. Merge ke `main`.
6. Naikkan `version` di `horizon-mod.toml` dan `CHANGELOG.md`.
7. Commit versi, merge.
8. Buat tag annotated/signed, push:

   ```bash
   git tag -s v0.1.0 -m "Day Counter 0.1.0"
   git push origin v0.1.0
   ```

9. Workflow `release` berjalan di GitHub Actions.
10. Verifikasi release:
    - unduh `.hmod` dari URL release;
    - cocokkan SHA-256 dengan `SHA256SUMS` dan `build-info.json`;
    - verifikasi `.minisig` dengan public key;
    - (bila tool tersedia) jalankan `cargo horizon-mod check` pada file release — ini pemeriksaan, bukan build.
11. Uji di game memakai **file release**, bukan `target/`.
12. Baru umumkan.

**Definition of Done tidak menerima** path lokal seperti `target/horizon-mod/daycounter.hmod` sebagai bukti. Bukti harus URL release + SHA + URL workflow run.

---

## 10. Instalasi dan pengujian

### 10.1 Prasyarat

- Launcher Horizon terbaru. AppImage `Elyhorizon-0.2.3-beta.1` adalah launcher lama; **perbarui launcher** sebelum menguji. Jangan memodifikasi AppImage.
- Punya Minecraft: Java Edition 26.3 yang legal; Horizon tidak menyertakan file game.
- Instance Horizon sudah di-`Prepare & play` minimal sekali.

### 10.2 Pasang mod

1. Unduh `daycounter.hmod` dari GitHub Releases.
2. Letakkan di `<game folder>/horizon-mods/daycounter.hmod`.
3. Aktifkan lewat launcher, atau tambahkan ke `<game folder>/horizon-mods.txt`:

   ```text
   mod.daycounter:true
   ```

4. Restart game.

**Jangan** menaruh content mod di `horizon-native-mods/`.

### 10.3 Matriks uji manual

| Kasus | Harapan |
|---|---|
| Dunia baru | action bar `DAY 0` |
| `/time set 25000` | `DAY 1` |
| Tidur | hari ikut maju |
| Keluar lalu masuk lagi | angka tetap benar |
| `/reload` | tidak crash; fungsi tetap jalan |
| Single-player | tampil |
| LAN | tampil untuk host |
| Server dengan mod | tampil untuk pemain |
| Tanpa mod | tidak ada perubahan |

Jika ada bug: perbaiki source, naikkan versi, ulangi alur rilis. **Jangan** memperbaiki file `.hmod` release secara manual.

### 10.4 Kenapa uji in-game tidak di CI

Horizon membutuhkan file Minecraft milik pengguna dan akun. CI tidak boleh mengunduh/menyertakan file tersebut. Karena itu CI hanya memvalidasi paket; uji game adalah langkah manual dengan artifact release.

---

## 11. Supply chain dan realita registry

Per 5 Desember 2026:

- `https://github.com/horizon-rust/horizon` → **404**
- `https://github.com/horizon-rust/horizon-mods` → **404**
- `https://horizon-rust.github.io/horizon-mods/index.json` → **404**
- `cargo-horizon-mod` dan `horizon-mod-api` → **tidak ada di crates.io**

Artinya:

1. `cargo install --git https://github.com/horizon-rust/horizon cargo-horizon-mod` **tidak bisa** dijalankan hari ini.
2. Registry resmi tidak bisa dipakai sampai endpoint pulih.
3. Build proyek ini **tidak boleh** bergantung pada toolchain yang hilang. Packer deterministik (`tools/build_hmod.py`, hanya stdlib Python) adalah satu-satunya builder.
4. Mirror/fork publik hanya boleh dipakai untuk **pemeriksaan** (`cargo horizon-mod check`), bukan untuk build, dan hanya jika di-pin ke commit SHA penuh serta disetujui maintainer. Jangan pernah memakai branch `main`/`master` sebagai pin.
5. Jangan membuat registry tandingan atau mengunggah ke tempat lain tanpa persetujuan.

Aturan supply chain:

- Pin GitHub Actions milik GitHub ke major tag (`@v4`, `@v5`); action pihak ketiga ke commit SHA.
- Jangan memakai `pull_request_target` dengan secrets.
- Jangan mencetak secret; jangan `set -x` pada langkah signing.
- Aktifkan Dependabot untuk Actions.

---

## 12. Publikasi ke registry (nanti, setelah endpoint pulih)

Registry memakai pull request ke `horizon-rust/horizon-mods`, bukan upload form untuk `.hmod` baru.

Syarat sebelum submit:

1. Source publik, license SPDX, release asset bisa diunduh.
2. `version` baru dan belum pernah dipublikasikan.
3. `cargo horizon-mod check <file>` **lulus** pada file release. Ini wajib dijalankan saat tool tersedia; sampai saat itu submission ditunda.
4. File ditandatangani; public key tersedia.

Langkah:

1. Buat PR yang menambahkan/mengubah `mods/daycounter.toml` dengan id, versi, nama file, SHA-256, dan link:

   ```text
   https://github.com/Rzfan03/day-counter/releases/download/v<version>/daycounter.hmod
   ```

2. Jelaskan di deskripsi PR bahwa file dibuat GitHub Actions; lampirkan URL run + `build-info.json`.
3. Tunggu review manusia.
4. Jangan mengubah file setelah submit. Perbaikan = versi baru.

Karena id `day_counter` sudah dipakai CGRLabs, **jangan** memakai id itu. `daycounter` masih bebas per 5 Desember 2026; verifikasi ulang.

---

## 13. Versioning dan kompatibilitas

- SemVer: `MAJOR.MINOR.PATCH`.
- `MAJOR` = perubahan perilaku yang terlihat pemain atau format data.
- `MINOR` = fitur baru yang kompatibel.
- `PATCH` = perbaikan bug.
- `id` tidak pernah berubah.
- `api = "0.2"` sampai ada migrasi resmi.
- Setiap rilis diuji pada build Horizon 26.3 yang menjadi target.

---

## 14. Checklist Definition of Done

- [ ] `rules.md` ada dan tidak dilanggar.
- [ ] `horizon-mod.toml` valid; `id = daycounter`; `version` = tag.
- [ ] Semua file berada di `data/` yang benar.
- [ ] `ci/check` hijau di GitHub Actions.
- [ ] Release dibuat `.github/workflows/release.yml`, bukan lokal.
- [ ] Hanya satu `.hmod` di release.
- [ ] `SHA256SUMS` cocok dengan asset.
- [ ] `.minisig` valid dengan public key.
- [ ] `build-info.json` memuat commit + URL run.
- [ ] Attestation ada.
- [ ] Uji in-game memakai file release (bukan `target/`).
- [ ] `README.md` memuat link release dan cara pasang.
- [ ] `CHANGELOG.md` diperbarui.
- [ ] Tidak ada `target/`, `.hmod`, `.wasm`, `.minisig`, atau `SHA256SUMS` di git.
- [ ] Tidak ada build lokal yang diklaim sebagai bukti.

---

## 15. Daftar larangan cepat

**DILARANG:**

```text
python3 tools/build_hmod.py            (di lokal)
cargo horizon-mod build
cargo horizon-mod build --wasm
zip/7z manual untuk .hmod
minisign lokal untuk rilis
gh release create lokal
commit target/ atau *.hmod
upload artifact hasil build lokal
install dari branch/commit untuk pemain
mengubah asset release yang sudah terbit
memakai id day_counter
menyalin kode/aset mod lain tanpa license/attribution
menambahkan native/wasm tanpa ADR
memodifikasi AppImage Elyhorizon
mengklaim selesai tanpa URL workflow + release + SHA
```

**DIIZINKAN di lokal:**

```text
edit source
python3 tools/validate.py
git commit/push/PR
baca log CI
unduh release
verifikasi SHA-256 dan minisign
uji in-game dengan file release
```

---

## 16. Referensi

- Make a mod — <https://playhorizon.dev/docs/make-a-mod>
- The manifest — <https://playhorizon.dev/docs/mod-manifest>
- Mod code — <https://playhorizon.dev/docs/mod-code>
- Content mods — <https://playhorizon.dev/docs/content-mods>
- Test a mod — <https://playhorizon.dev/docs/test-a-mod>
- Publish a mod — <https://playhorizon.dev/docs/publish-a-mod>
- Mods and data packs — <https://playhorizon.dev/docs/mods>
- Day Counter (CGRLabs) — <https://playhorizon.dev/mods/day_counter>
- Source Day Counter — <https://github.com/CGRLabs/day-counter>
- Launcher AppImage yang diberikan — `Elyhorizon-0.2.3-beta.1-linux-x86_64.AppImage` (launcher, bukan game)
- Repo proyek — <https://github.com/Rzfan03/day-counter>

---

## 17. Kalimat penutup yang mengikat

> **Build di lokal = pelanggaran.**
> **Build di GitHub Actions = satu-satunya cara.**
> **Release asset + SHA + signature = satu-satunya artifact yang boleh dipakai pemain.**
> **Tidak ada “sekali ini saja”.**
