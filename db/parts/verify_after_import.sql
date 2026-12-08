-- 重导后验收：published_at 必须全部早于 NOW(3)，且分类内严格递减
USE codeinterview;

SELECT '① 新增题数' AS chk;
SELECT COUNT(*) AS new_questions FROM question WHERE id BETWEEN 1301 AND 1460;

SELECT '② 未来时间（必须为 0）' AS chk;
SELECT COUNT(*) AS future_rows FROM question
WHERE id BETWEEN 1301 AND 1460 AND published_at > NOW(3);

SELECT '③ 最早/最晚发布（距今分钟）' AS chk;
SELECT
  MIN(TIMESTAMPDIFF(MINUTE, published_at, NOW(3))) AS min_ago,
  MAX(TIMESTAMPDIFF(MINUTE, published_at, NOW(3))) AS max_ago
FROM question WHERE id BETWEEN 1301 AND 1460;

SELECT '④ 各分类窗口与首尾题' AS chk;
SELECT category_id, COUNT(*) AS n,
  MIN(TIMESTAMPDIFF(MINUTE, published_at, NOW(3))) AS newest_ago,
  MAX(TIMESTAMPDIFF(MINUTE, published_at, NOW(3))) AS oldest_ago,
  COUNT(DISTINCT published_at) AS distinct_pub
FROM question WHERE id BETWEEN 1301 AND 1460
GROUP BY category_id ORDER BY category_id;

SELECT '⑤ 分类内是否严格递减（应为 0 行）' AS chk;
SELECT a.id, a.category_id, a.published_at, b.id AS next_id, b.published_at AS next_pub
FROM question a
JOIN question b ON b.id = a.id + 1 AND b.category_id = a.category_id
WHERE a.id BETWEEN 1301 AND 1459 AND b.published_at >= a.published_at;

SELECT '⑥ 全库未来时间题（应为 0）' AS chk;
SELECT COUNT(*) AS any_future FROM question WHERE published_at > NOW(3);

SELECT '⑦ 首页最新列表前 10（published_at DESC, id DESC）' AS chk;
SELECT id, category_id, LEFT(title, 30) AS title, published_at
FROM question WHERE status = 1
ORDER BY published_at DESC, id DESC LIMIT 10;

SELECT '⑧ 孤儿/计数' AS chk;
SELECT
  (SELECT COUNT(*) FROM question_tag WHERE question_id BETWEEN 1301 AND 1460) AS tag_links,
  (SELECT COUNT(*) FROM question_tag qt LEFT JOIN question q ON q.id = qt.question_id WHERE q.id IS NULL) AS orphans,
  (SELECT COUNT(*) FROM tag WHERE id BETWEEN 148 AND 162) AS new_tags,
  (SELECT COUNT(*) FROM question) AS total_questions;
