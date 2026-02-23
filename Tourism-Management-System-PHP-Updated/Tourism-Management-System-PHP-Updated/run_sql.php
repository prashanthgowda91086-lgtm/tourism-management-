<?php
include 'tms/includes/config.php';

$sql = file_get_contents('SQL FIle/tms.sql');

// Split the SQL into individual statements
$statements = array_filter(array_map('trim', explode(';', $sql)));

foreach ($statements as $statement) {
    if (!empty($statement) && !preg_match('/^--/', $statement)) {
        try {
            $dbh->exec($statement);
            echo "Executed: " . substr($statement, 0, 50) . "...\n";
        } catch (PDOException $e) {
            echo "Error executing: " . $e->getMessage() . "\n";
        }
    }
}

echo "SQL execution completed.\n";
?>