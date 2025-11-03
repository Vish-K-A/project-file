// Wait for the entire HTML document to be loaded before running the script
document.addEventListener('DOMContentLoaded', function() {
    
    // Select the navigation toggler button and the links container
    const navToggler = document.getElementById('navToggler');
    const navLinks = document.getElementById('navLinks');

    // Make sure both elements were found before adding the event listener
    if (navToggler && navLinks) {
        // Add a click event listener to the toggler button
        navToggler.addEventListener('click', function() {
            // Toggle the 'is-active' class on the navigation links.
            // This class will be used by your CSS to show/hide the menu.
            navLinks.classList.toggle('is-active');
        });
    }

});

