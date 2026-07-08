# Informative website for a historic house
### Video Demo:[]
#### Description:
This web app functions as an informative site giving all relevant information on a specific historic house in Latvia. 

The app was built in VSCode Desktop. It uses Python, SQLite, HTML, CSS and JavaScript. The app has been built so that it functions properly on both desktop and mobile. The code features lots of comments explaining it so in this file I will broadly go over each of the web pages.

__Home page__ - just as every other page in the web app, the homepage features a nav bar for easy navigation and a band at the bottom with contact information. The nav bar comes from Bootstrap. The rest of the page features short descriptions of and links to the other pages of the web app.

__Gallery page__ - perhaps the most sophisticated part of the web app. I wanted it to have a gallery which could be easily added or removed from through an admin panel (more on that later on). This was done using a .db table. Since I wanted to move on from using the CS50 library, there was some extra code that was needed to use the .db file in Python. The .schema for the table is as follows: 

*CREATE TABLE gallery_items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    description TEXT NOT NULL,
    image_filename TEXT NOT NULL,
    photo_date TEXT NOT NULL,
    category TEXT,
    is_published INTEGER DEFAULT 1,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);*

Later on Python adds or removes from this table. is_published is not used in this version of the web app but is there for future versions. Flask simply loops through the table, displaying each row as a seperate item on the page. The idea is that the owners of the site can constantly add new photos to the site, such as recent events at the house or interesting archive photos. That is why each photo needs a date specified for it - users can filter the photos to sort by most recent or oldest. The photos can also filter by category - events, exterior, interior. Each photo has an event listener - if a photo is clicked, using JavaScript and CSS the clicked photo gets viewed in fullscreen mode. 

__About page__ - a very simple and minimally styled page, nothing much to say here.

__Admin pages__ - I wanted the owners of the house to be able to add content to the gallery from any device. To do this, I created an admin panel. I created a password hash and hardcoded it along with a username. All of the admin pages have a login_required decorator. Login_required checks if the user requesting the page is logged in (using session of course), if not, then a log in page is rendered. There is also a log out option option which just clears the session and redirects the admin to the regular home page. I did not want regular users of the site to be able to see a "Log in" page, so the way the admin pages are accessed are simply by typing "/admin/gallery" for example.

__Admin gallery__ - same logic as the regular gallery, but without any filter options.

__Admin gallery new__ - same as login_required, admin_gallery_new also takes 2 methods - post and get. If accessed by post, a very primitive page without any CSS styling opens up. This is where the admin can add new photos, their descriptions, titles, dates and categories. The python code features a lot of checks so that there aren't any blank values, incorrect file formats or photo dates. secure_filename ensures all malicous filenames are taken care of and the filename is also formatted with a Unix timestamp so that the database can handle photos with the same file name. Currently all the photos save to my device, but of course when the site goes public they will save to a cloud. Then all of the data gets inserted into the gallery table. Of course, the photo file itself does not get added to the table, instead, the file name of the photo, which Python references when rendering the gallery and fetches the file with that file name from storage. 

__Admin gallery delete__ - just deletes from the table using the id of the item.

__styles.css__ - the skeleton for all of the styling was done by AI. After that, I changed and adjusted things as I liked.

    /* HERO */
    .hero-content h1 {
        font-size: 2.6rem;
    }

    /* INDEX FEATURE LINKS */
    .feature-links {
        display: flex;
        flex-direction: column;
        padding: 0;
    }

    .feature-image {
        min-height: 280px;
    }

    .feature-image img {
        height: 280px;
    }

    .feature-text {
        margin-left: 0;
        margin-right: 0;
        padding: 2rem 1.5rem;
    }

    /* APSKATĪŠANA HERO */
    .apskatisana-hero-content h2 {
        font-size: 1.9rem;
    }

    .apskatisana-hero-content p {
        font-size: 1rem;
    }

    /* GALLERY GRID */
    .gallery-grid {
        grid-template-columns: 1fr;
        gap: 1.5rem;
        padding: 2rem 1.5rem;
    }

    /* GALLERY TOOLBAR / FILTERS */
    .gallery-toolbar {
        flex-direction: column;
        align-items: stretch;
        gap: 1rem;
        padding: 1.5rem 1.5rem 0;
    }

    .gallery-toolbar h1 {
        font-size: 2rem;
    }

    .gallery-filter-form {
        flex-direction: column;
    }

    .gallery-filter-form select,
    .gallery-filter-form button {
        width: 100%;
    }

    /* LIGHTBOX */
    .lightbox-close {
        top: 0.5rem;
        right: 1rem;
        font-size: 2.2rem;
    }

    /* ADMIN FORM TEXTAREA */
    .admin-form textarea {
        width: 100% !important;
        height: 200px !important;
    }


    /* Tablets */
    @media (max-width: 992px) and (min-width: 769px) {
    .gallery-grid {
        grid-template-columns: repeat(2, 1fr);
    }