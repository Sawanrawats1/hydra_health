<?php
// Include the database connection file
require_once 'config.php';

// Check if the form was submitted
if ($_SERVER["REQUEST_METHOD"] == "POST") {
    // Collect and sanitize form data
    $name = $conn->real_escape_string($_POST['name']);
    $email = $conn->real_escape_string($_POST['email']);
    $mobile = $conn->real_escape_string($_POST['mobile']);
    $password = password_hash($_POST['password'], PASSWORD_DEFAULT); // Hash the password
    $userType = $conn->real_escape_string($_POST['userType']);
    $state = $conn->real_escape_string($_POST['state']);
    $district = $conn->real_escape_string($_POST['district']);
    $village = $conn->real_escape_string($_POST['village']);

    // Check if email already exists
    $check_email_sql = "SELECT id FROM users WHERE email = '$email'";
    $result = $conn->query($check_email_sql);

    if ($result->num_rows > 0) {
        // Email already exists
        echo "❌ Error: The email address is already registered.";
    } else {
        // Prepare SQL statement to insert data
        $sql = "INSERT INTO users (name, email, mobile, password, userType, state, district, village) VALUES ('$name', '$email', '$mobile', '$password', '$userType', '$state', '$district', '$village')";
        
        // Execute the query
        if ($conn->query($sql) === TRUE) {
            echo "✅ New record created successfully";
            // Optional: Redirect the user to a login page or dashboard
            // header("Location: login.html");
            // exit();
        } else {
            echo "❌ Error: " . $sql . "<br>" . $conn->error;
        }
    }
}

// Close the connection
$conn->close();
?>