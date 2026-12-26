SELECT
  repo.id AS repo_id,
  ANY_VALUE(repo.name) AS repo_name,
  COUNT(DISTINCT actor.id) AS pr_people
FROM `githubarchive.month.2023*`
WHERE type = 'PullRequestEvent'
  AND actor.login NOT LIKE '%[bot]'
GROUP BY repo_id
HAVING pr_people >= 50
ORDER BY repo_id
