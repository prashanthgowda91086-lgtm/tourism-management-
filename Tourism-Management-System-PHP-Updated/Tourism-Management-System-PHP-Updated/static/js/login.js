function handleLogin(event) {
    event.preventDefault();

    // Clear previous errors
    document.getElementById('emailError').textContent = '';
    document.getElementById('passwordError').textContent = '';
    document.getElementById('emailError').classList.remove('show');
    document.getElementById('passwordError').classList.remove('show');

    const email = document.getElementById('email').value.trim();
    const password = document.getElementById('password').value;

    let hasError = false;

    // Email validation
    if (!email) {
        document.getElementById('emailError').textContent = 'Email is required';
        document.getElementById('emailError').classList.add('show');
        hasError = true;
    } else if (!isValidEmail(email)) {
        document.getElementById('emailError').textContent = 'Please enter a valid email address';
        document.getElementById('emailError').classList.add('show');
        hasError = true;
    }

    // Password validation
    if (!password) {
        document.getElementById('passwordError').textContent = 'Password is required';
        document.getElementById('passwordError').classList.add('show');
        hasError = true;
    } else if (password.length < 6) {
        document.getElementById('passwordError').textContent = 'Password must be at least 6 characters';
        document.getElementById('passwordError').classList.add('show');
        hasError = true;
    }

    if (!hasError) {
        // Show success message
        document.getElementById('successMessage').classList.add('show');

        // Simulate redirect after 2 seconds
        setTimeout(() => {
            alert('Login successful!\nEmail: ' + email + '\n\nIn production, you would be redirected to the dashboard.');
            document.getElementById('loginForm').reset();
            document.getElementById('successMessage').classList.remove('show');
        }, 1500);
    }
}

function isValidEmail(email) {
    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    return emailRegex.test(email);
}

// Real-time validation
document.addEventListener('DOMContentLoaded', function() {
    const emailInput = document.getElementById('email');
    const passwordInput = document.getElementById('password');

    if (emailInput) {
        emailInput.addEventListener('blur', () => {
            const email = emailInput.value.trim();
            if (email && !isValidEmail(email)) {
                document.getElementById('emailError').textContent = 'Invalid email format';
                document.getElementById('emailError').classList.add('show');
            } else {
                document.getElementById('emailError').classList.remove('show');
            }
        });
    }

    if (passwordInput) {
        passwordInput.addEventListener('blur', () => {
            const password = passwordInput.value;
            if (password && password.length < 6) {
                document.getElementById('passwordError').textContent = 'Password must be at least 6 characters';
                document.getElementById('passwordError').classList.add('show');
            } else {
                document.getElementById('passwordError').classList.remove('show');
            }
        });
    }
});
