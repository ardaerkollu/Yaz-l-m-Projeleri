<?php
$timezones = DateTimeZone::listIdentifiers();
$popularTimezones = [
    'Europe/Istanbul',
    'UTC',
    'Europe/London',
    'Europe/Berlin',
    'America/New_York',
    'America/Los_Angeles',
    'Asia/Tokyo',
    'Asia/Dubai',
    'Australia/Sydney',
];

$now = new DateTime('now', new DateTimeZone('Europe/Istanbul'));
$sourceTimezone = $_POST['source_timezone'] ?? 'Europe/Istanbul';
$targetTimezone = $_POST['target_timezone'] ?? 'UTC';
$datetimeInput = $_POST['datetime'] ?? $now->format('Y-m-d\TH:i');
$result = null;
$error = null;

if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    try {
        if (!in_array($sourceTimezone, $timezones, true) || !in_array($targetTimezone, $timezones, true)) {
            throw new Exception('Lutfen gecerli bir zaman dilimi secin.');
        }

        $sourceDate = DateTime::createFromFormat(
            'Y-m-d\TH:i',
            $datetimeInput,
            new DateTimeZone($sourceTimezone)
        );

        if (!$sourceDate) {
            throw new Exception('Tarih ve saat bilgisini kontrol edin.');
        }

        $targetDate = clone $sourceDate;
        $targetDate->setTimezone(new DateTimeZone($targetTimezone));

        $result = [
            'source' => $sourceDate,
            'target' => $targetDate,
            'difference' => ($targetDate->getOffset() - $sourceDate->getOffset()) / 3600,
        ];
    } catch (Exception $exception) {
        $error = $exception->getMessage();
    }
}

function timezoneOptions(array $timezones, array $popularTimezones, string $selected): string
{
    $html = '<optgroup label="Sik kullanilanlar">';
    foreach ($popularTimezones as $timezone) {
        $safeTimezone = htmlspecialchars($timezone, ENT_QUOTES, 'UTF-8');
        $isSelected = $timezone === $selected ? ' selected' : '';
        $html .= "<option value=\"{$safeTimezone}\"{$isSelected}>{$safeTimezone}</option>";
    }
    $html .= '</optgroup><optgroup label="Tum zaman dilimleri">';

    foreach ($timezones as $timezone) {
        if (in_array($timezone, $popularTimezones, true)) {
            continue;
        }

        $safeTimezone = htmlspecialchars($timezone, ENT_QUOTES, 'UTF-8');
        $isSelected = $timezone === $selected ? ' selected' : '';
        $html .= "<option value=\"{$safeTimezone}\"{$isSelected}>{$safeTimezone}</option>";
    }

    return $html . '</optgroup>';
}

function formatOffset(DateTime $date): string
{
    $seconds = $date->getOffset();
    $sign = $seconds >= 0 ? '+' : '-';
    $seconds = abs($seconds);
    $hours = floor($seconds / 3600);
    $minutes = floor(($seconds % 3600) / 60);

    return sprintf('UTC%s%02d:%02d', $sign, $hours, $minutes);
}

function formatTurkishDate(DateTime $date): string
{
    $days = [
        'Monday' => 'Pazartesi',
        'Tuesday' => 'Sali',
        'Wednesday' => 'Carsamba',
        'Thursday' => 'Persembe',
        'Friday' => 'Cuma',
        'Saturday' => 'Cumartesi',
        'Sunday' => 'Pazar',
    ];

    return $date->format('d.m.Y') . ' ' . $days[$date->format('l')];
}
?>
<!DOCTYPE html>
<html lang="tr">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Zaman Dilimi Donusturucu</title>
    <link rel="stylesheet" href="style.css">
</head>
<body>
    <main class="app-shell">
        <section class="hero">
            <div>
                <p class="eyebrow">PHP Web Tasarim</p>
                <h1>Zaman Dilimi Donusturucu</h1>
                <p class="intro">
                    Sectiginiz tarih ve saati PHP'nin DateTime ve DateTimeZone siniflariyla
                    baska bir zaman dilimine cevirir.
                </p>
            </div>
            <div class="clock-panel" aria-label="Anlik Istanbul saati">
                <span>Europe/Istanbul</span>
                <strong><?php echo htmlspecialchars($now->format('H:i'), ENT_QUOTES, 'UTF-8'); ?></strong>
                <small><?php echo htmlspecialchars($now->format('d.m.Y'), ENT_QUOTES, 'UTF-8'); ?></small>
            </div>
        </section>

        <section class="converter-layout">
            <form method="post" class="converter-form">
                <label>
                    Tarih ve saat
                    <input
                        type="datetime-local"
                        name="datetime"
                        value="<?php echo htmlspecialchars($datetimeInput, ENT_QUOTES, 'UTF-8'); ?>"
                        required
                    >
                </label>

                <label>
                    Kaynak zaman dilimi
                    <select name="source_timezone" required>
                        <?php echo timezoneOptions($timezones, $popularTimezones, $sourceTimezone); ?>
                    </select>
                </label>

                <label>
                    Hedef zaman dilimi
                    <select name="target_timezone" required>
                        <?php echo timezoneOptions($timezones, $popularTimezones, $targetTimezone); ?>
                    </select>
                </label>

                <button type="submit">Donustur</button>
            </form>

            <aside class="result-panel">
                <?php if ($error): ?>
                    <div class="message error"><?php echo htmlspecialchars($error, ENT_QUOTES, 'UTF-8'); ?></div>
                <?php elseif ($result): ?>
                    <p class="result-label">Donusturulen saat</p>
                    <h2><?php echo htmlspecialchars($result['target']->format('H:i'), ENT_QUOTES, 'UTF-8'); ?></h2>
                    <p class="result-date">
                        <?php echo htmlspecialchars(formatTurkishDate($result['target']), ENT_QUOTES, 'UTF-8'); ?>
                    </p>

                    <div class="comparison">
                        <div>
                            <span>Kaynak</span>
                            <strong><?php echo htmlspecialchars($result['source']->format('d.m.Y H:i'), ENT_QUOTES, 'UTF-8'); ?></strong>
                            <small><?php echo htmlspecialchars($sourceTimezone . ' / ' . formatOffset($result['source']), ENT_QUOTES, 'UTF-8'); ?></small>
                        </div>
                        <div>
                            <span>Hedef</span>
                            <strong><?php echo htmlspecialchars($result['target']->format('d.m.Y H:i'), ENT_QUOTES, 'UTF-8'); ?></strong>
                            <small><?php echo htmlspecialchars($targetTimezone . ' / ' . formatOffset($result['target']), ENT_QUOTES, 'UTF-8'); ?></small>
                        </div>
                    </div>

                    <p class="note">
                        Saat farki: <?php echo htmlspecialchars(number_format($result['difference'], 1), ENT_QUOTES, 'UTF-8'); ?> saat
                    </p>
                <?php else: ?>
                    <p class="result-label">Sonuc alani</p>
                    <h2>Hazir</h2>
                    <p class="result-date">Bir tarih ve iki zaman dilimi secip donusturun.</p>
                <?php endif; ?>
            </aside>
        </section>
    </main>
</body>
</html>
