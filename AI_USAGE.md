# AI istifadəsi

**Alət:** Claude (Anthropic).

**Harada istifadə olunub:**
- `src/` və `addimlar/` qovluqlarındakı kod (təmizləmə addımları, birləşdirmə, pivot, Polars lazy versiyası) və addım-addım təlimat AI ilə hazırlanıb.
- `REPORT.md` və `DECISIONS.md` üçün şablon mətn və Word faylını yaradan skript (`src/make_word.py`) AI ilə hazırlanıb.

- İcra mərhələsində Claude Code (AI agent) mənim kompüterimdə işlədi: venv-i qurdu, datanı mənim ID-imlə yaratdı, 10 təmizləmə addımını bir-bir tətbiq edib hər birini ayrıca commit etdi, skriptləri işlətdi, PowerShell pəncərələrinin ekran görüntülərini çəkdi və `REPORT.md`, `DECISIONS.md`-dəki rəqəmləri bu nəticələrdən doldurdu.

**Özüm etdiklərim:**
- Bütün işin mənim kompüterimdə, mənim ID-imlə aparılmasını təmin etdim.
- Nəticələri, hesabatı və kodu yoxladım və müdafiəyə hazırlaşdım.

**Müdafiədə izah etməli olduğum yerlər:** hər təmizləmə addımı (`c1`–`c4`, `o1`–`o6`) və onların ardıcıllığı, outlier həddinin necə tapıldığı (`src/rules.py`), `validate="many_to_one"` və `indicator=True`, qaydalardan biri dəyişəndə sətir sayının necə dəyişdiyi.


## GitHub-a köçürmə
18.12.2026: ChatGPT təqdim edilmiş ZIP paketindəki Git mərhələlərini Fidanın GitHub repository-sinə köçürdü; hesabat və kodda ID rəqəm formasında göstərildi. İlkin ölçmələr, mövcud ekran görüntüləri və nəticələr paketdən götürülüb; ChatGPT bu ölçmələri yenidən icra etməyib. GitHub-da commit-lər köçürmə vaxtı yaradılıb, əvvəlki commit SHA-ları orijinal paketə aiddir.
