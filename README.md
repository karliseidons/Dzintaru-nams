# Informative website for a historic house
### Video Demo:[https://youtu.be/ktmUDnhKlxI]
#### Description:
This web app functions as an informative site giving all relevant information on a specific historic house in Latvia.
The goal of the project was to create a website which could actually be used by the owners of the house in the future. Rather than simply displaying information, I wanted the website to be easy to update without having to edit any code. This is why I decided to build an admin panel with support for uploading and deleting gallery images. The gallery then updates automatically based on the contents of the database. 

The app was built in VSCode Desktop. It uses Python, SQLite, HTML, CSS and JavaScript. The app has been built so that it functions properly on both desktop and mobile. The code features lots of comments explaining it so in this file I will broadly go over the contents of the web app.

__app.py__ - this file contains all of the Flask routes and the majority of the backend logic. It renders the public pages, authentication for the admin pages, database access, image uploading and deletion, gallery filtering and validation of user input. I chose to move away from the CS50 library.

__HTML pages__ - All of the HTML pages feature a nav bar for easy navigation and a band at the bottom with contact information. The nav bar was created using boostrap and then customized. All of the pages have the same color scheme (dark green and white), which was chosen based on the colors of the interior of the house. The font is the same across all pages, Times New Roman, to help portray that classical atmosphere of the house.

__layout.html__ - contains the common structure shared by all of the pages. It contains the navigation bar, Bootstrap imports, link to the CSS file and the contact information band at the bottom. The other HTML pages extend this file using Jinja so that I don't have to repeat the same code on every page.

__Home page__ - I wanted the home page to function as a funnel into the other pages. Each link to a different page has an interesting photo and a little bit of text, which I feel captures user's interest and draws them in. There is slight variation in how the feature cards work on desktop compared to mobile. This is due to the difference in screen width, so I had to deal with these two cases seperately.

__History page__ - a simple page giving the users the needed historic context. Same as with the rest of the project, I used Bootstrap classes in this page. In particular, they were very helpful with controlling how much screen space the photo and the text gets.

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

Later on Python adds or removes from this table. is_published is not used in this version of the web app but is there for future versions of the website. Flask simply loops through the table, displaying each row as a seperate item on the page. The idea is that the owners of the site can constantly add new photos to the site, such as recent events at the house or interesting archive photos. That is why each photo needs a date specified for it - users can filter the photos to sort by most recent or oldest. The photos can also filter by category - events, exterior, interior. Each photo has an event listener - if a photo is clicked, using JavaScript and CSS the clicked photo gets viewed in fullscreen mode. 

__gallery.db__ - the SQLite database containing the gallery_items table. The database stores information about each photograph, while the actual image files are stored separately.

__About page__ - a very simple and minimally styled page, nothing much to say here.

__Admin pages__ - I wanted the owners of the house to be able to add content to the gallery from any device. To do this, I created an admin panel. I created a password hash and hardcoded it along with a username. All of the admin pages have a login_required decorator. Login_required checks if the user requesting the page is logged in (using session of course), if not, then a log in page is rendered. There is also a log out option which just clears the session and redirects the admin to the regular home page. I did not want regular users of the site to be able to see a "Log in" option anywhere on the page, so the way the admin pages are accessed are simply by typing "/admin/gallery" for example.

__Admin gallery__ - same logic as the regular gallery, the page loops through the gallery database, but without any filter options. There are also two buttons - one to add a photo and one to log out.

__Admin gallery new__ - same as login_required, admin_gallery_new also takes 2 methods - post and get. If accessed by post, a very primitive page without any CSS styling opens up. This is where the admin can add new photos, their descriptions, titles, dates and categories. The python code features a lot of checks so that there aren't any blank values, incorrect file formats or photo dates. secure_filename ensures all malicous filenames are taken care of and the filename is also formatted with a Unix timestamp so that the database can handle photos with the same file name. Currently all the photos save to my device, but of course when the site goes public they will save to a cloud. Then all of the data gets inserted into the gallery table. Of course, the photo file itself does not get added to the table, instead, the file name of the photo, which Python references when rendering the gallery and fetches the file with that file name from storage. There is also a delete option. However, the file itself does not get deleted from storage, only the filename from the database.

__Admin gallery delete__ - just deletes from the table using the id of the item.

__styles.css__ - the base of the CSS was done by AI, one page at a time. I then altered some of the CSS to my liking, but in large it was not something I was very involved in as I don't enjoy CSS.