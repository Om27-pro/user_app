# Blog Integration (Flask + MySQL)

This adds a simple blog system with 4 categories (Mental Health, Heart Disease, Covid19, Immunization). Doctors can create posts (and mark them draft). Patients can browse published posts category-wise.

## What was added
- `models.py` with SQLAlchemy models for `User` and `BlogPost`
- `blog.py` Blueprint with routes:
  - `GET /blog/` – lists non-draft posts by category (patient view)
  - `GET|POST /blog/create` – doctor creates post (with image, draft flag)
  - `GET /blog/mine` – doctor views posts authored by them
  - `GET /blog/<id>` – post details (drafts only visible to the author)
- Templates: `blog_list.html`, `blog_create.html`, `blog_my_posts.html`, `blog_detail.html`
- `mysql_schema.sql` for creating MySQL tables
- `requirements.txt` and `.env.sample`
- `app.py` updated to use MySQL via SQLAlchemy and register the blog blueprint

## Setup
1. Create and fill `.env` (copy from `.env.sample`).
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Create MySQL database and tables:
   - Either run the app once (it will try `db.create_all()`), **or**
   - Run the SQL:
     ```sql
     SOURCE mysql_schema.sql;
     ```
4. Ensure there are users in the `users` table. Example:
   ```sql
   INSERT INTO users (username, email, role) VALUES
   ('drsmith','drsmith@example.com','doctor'),
   ('alice','alice@example.com','patient');
   ```
5. Start the app:
   ```bash
   python app.py
   ```

## Notes
- Images are saved under `static/uploads/blog_images`.
- Summary is truncated to **15 words** on list view using the `truncate15` filter.
- Replace the demo login with your real authentication.