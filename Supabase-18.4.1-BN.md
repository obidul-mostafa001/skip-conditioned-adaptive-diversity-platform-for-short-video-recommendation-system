# Drift 18.4.1 • Supabase Free, Render ও Vercel

স্ক্রিনশটের project drift-recommendation, region Mumbai (ap-south-1)। নতুন Neon, Cloudflare বা custom domain লাগবে না। Supabase-এর GitHub integration খালি থাকলেও চলবে। React সরাসরি database ব্যবহার করবে না। Render FastAPI দিয়ে login ও ranking হবে। এই guide আগের R2 ও Neon নির্দেশনার জায়গায় ব্যবহার করো।

## ১। প্রস্তুতি

Drift-18.4.1-Source.zip extract করো। পাশাপাশি Phase18.3.zip (পূর্ণ ২৫৮ MB) মূল নামে রাখো। দ্বিতীয়টি extract করার দরকার নেই। Python 3.12, Git আর internet লাগবে। পুরোনো Render service বা database এখনই redeploy বা delete কোরো না। আগের SQLite-এ প্রয়োজনীয় account বা history থাকলে আগে private backup ও আলাদা migration লাগবে। এই পদ্ধতি নতুন project-এ খালি user history দিয়ে শুরু করে।

## ২। Database

Supabase dashboard → drift-recommendation → SQL Editor → New query। নতুন project-এ backend/supabase.sql-এর পুরো লেখা paste করে Run করো। ফলাফলে anon_access ও user_access দুটোই false হওয়া উচিত। এই SQL শুধু drift schema তৈরি করে। কোনো existing table মুছে না। Data API-এর exposed schemas-এ drift যোগ কোরো না।

Project overview থেকে Copy দিয়ে Project URL নাও। তারপর Connect → Session pooler → URI। সেখান থেকে @ এবং :5432-এর মাঝের hostname-টুকু নাও। উদাহরণ aws-0-ap-south-1.pooler.supabase.com। dashboard-এ ভিন্ন সংখ্যা থাকলে dashboard-এরটিই ব্যবহার করো। পুরো URI, port 6543 বা db.<ref> ধরনের direct host পেস্ট কোরো না। Database password আলাদা রাখবে। Code special character encode করে। Project তৈরির সময় নির্ধারিত database password লাগবে, GitHub বা Supabase login password নয়।

## ৩। Storage

Storage → Buckets → New bucket। নাম হুবহু drift-media। Public bucket চালু করো। Public URL পেলে যে কেউ ভিডিও দেখতে পারবে। Write permission জনসাধারণকে দেবে না। শুধু প্রকাশযোগ্য media রাখো। Upload-এর আগে Phase18.1-Credits.csv দেখে প্রযোজ্য attribution, share-alike এবং ব্যক্তির ছবি ব্যবহারের অধিকার যাচাই করো।

Storage settings-এর S3 Connection বা S3 access keys অংশে প্রয়োজন হলে S3 চালু করে নতুন access key তৈরি করো। Access Key ID ও Secret Access Key শুধু স্থানীয় upload-এর জন্য। এগুলো project-এর সব bucket-এ উচ্চ ক্ষমতা দেয়। anon, publishable, service_role বা database password দিয়ে uploader চলবে না। কোনো secret chat, screenshot, GitHub, Vercel বা frontend-এ দেবে না।

## ৪। প্রথমে দুইটি ফাইল, তারপর পুরো catalog

Drift/backend directory-তে terminal খোলো। Windows PowerShell হলে নিচের command চালাও। Phase18.3.zip-এর actual path বসাও। Activation প্রয়োজন নেই।

    py -3.12 -m venv .venv
    .\.venv\Scripts\python.exe -m pip install -r requirements.txt "boto3>=1.36,<2"
    $pack = "C:\Users\YOURNAME\Downloads\Phase18.3.zip"
    .\.venv\Scripts\python.exe -m app.supabase_upload "$pack"
    .\.venv\Scripts\python.exe -m app.supabase_upload "$pack" --sample

Linux বা Kali Linux হলে Python 3.12 ব্যবহার করো।

    python3.12 -m venv .venv
    source .venv/bin/activate
    python -m pip install -r requirements.txt "boto3>=1.36,<2"
    pack="$HOME/Downloads/Phase18.3.zip"
    python -m app.supabase_upload "$pack"
    python -m app.supabase_upload "$pack" --sample

প্রথম command-এ Verified 2081 media files, 256.62 MB দেখতে হবে। --sample চালালে Project URL, S3 Access Key ID ও S3 Secret চাইবে। শেষ দুটি terminal-এ দেখা যাবে না। আগে একটি MP4 ও JPG upload হবে। Sample passed হলে নিচের প্রযোজ্য command চালাও।

Windows PowerShell

    .\.venv\Scripts\python.exe -m app.supabase_upload "$pack" --apply

Linux

    python -m app.supabase_upload "$pack" --apply

আবার একই তথ্য দাও। বর্তমান অঞ্চল ap-south-1 ধরে নেওয়া হয়েছে। সফল হলে CDN_RECEIPT-এর সমান চিহ্নের ডান পাশটা রাখো। Upload বন্ধ হলে একই command আবার চালাও। একই path-এ একই size-এর ফাইল থাকলে uploader সেটি আবার লেখে না। প্রথম ১০০ byte এবং Content-Range মিলিয়ে দেখে। Size ভিন্ন হলে থেমে যায়। পুরোনো ফাইল review করো। 403 হলে S3 key ও region, 404 হলে bucket name ও public access, 206 check ব্যর্থ হলে public URL ও range response দেখো। Sample ব্যর্থ হলে পুরো upload বা deploy কোরো না। কাজ শেষ হলে অস্থায়ী S3 key revoke করো। ১,০০০টি MP4, ১,০০০টি JPG ও ৮১টি portrait বিকল্পের জন্য আলাদা catalog item তৈরি হয় না।

## ৫। GitHub

যাচাই করা main commit c56aed9214c18211527a18a5725a50e976b3a683। এই commit থেকে নতুন clean branch-এ সরাসরি Drift-18.4.1.patch ব্যবহার করো। এতে 18.3 ও Supabase দুটিই আছে। আগের patch আবার দেবে না। Patch repository-এর এক ধাপ বাইরে রাখো।

    git switch main
    git pull --ff-only
    git status --short
    git rev-parse HEAD
    git switch -c phase-18-4-1
    git apply --check ../Drift-18.4.1.patch
    git apply ../Drift-18.4.1.patch
    git add backend frontend .gitignore .gitattributes README.md RELEASE.md START-BN.md Supabase-18.4.1-BN.md
    git diff --cached --stat

Uncommitted কাজ বা patch conflict থাকলে আগে মিলিয়ে নাও। .env, password, database, ZIP বা media যেন staged না হয়। তারপর চালাও।

    git commit -m "Integrate Supabase storage and private PostgreSQL schema"
    git push -u origin phase-18-4-1

## ৬। Render

Dashboard → New → Web Service → existing GitHub repo → phase-18-4-1। নতুন staging service ব্যবহার করো। Free instance available থাকলে Free বাছাই করো। কোনো paid plan লাগলে আগে থামো। Docker runtime, Root Directory backend, Dockerfile ./Dockerfile, context . এবং Health Check /ready। Custom start command খালি রাখো। Dockerfile নিজেই validation, migration, install ও API চালায়। এক instance দিয়ে শুরু করো।

Render Environment-এ প্রতিটি variable আলাদা দাও। angle bracket ও উদাহরণ বাদ দিয়ে নিজের value বসাও।

    PRODUCTION=true
    SEED_DEMO=false
    SUPABASE_PROJECT_URL=<overview থেকে project URL>
    SUPABASE_POOLER_HOST=<Session pooler hostname>
    SUPABASE_DB_PASSWORD=<মূল database password>
    CDN_RECEIPT=<upload command থেকে>
    JWT_SECRET_KEY=<নিজের random secret>
    ACCESS_TOKEN_EXPIRE_MINUTES=60
    ADMIN_USER_ID=0
    CORS_ORIGINS=https://skip-conditioned-adaptive-diversity.vercel.app

JWT secret তৈরির জন্য নিজের কম্পিউটারে চালাও।

    python -c "import secrets; print(secrets.token_urlsafe(64))"

DATABASE_URL, MEDIA_BASE, S3 keys বা AWS variables Render-এ আলাদা লাগবে না। URL ও bucket path code তৈরি করে। Logs-এ Installed catalog size 1000 দেখো। /ready-তে assets 1000 এবং /api/videos/catalog/status-এ দশটি category-তে ১০০টি করে যাচাই করো। নিজের account তৈরি করে SQL Editor-এ নিজের নাম দিয়ে ID দেখো। সেই ID যাচাই করে তবেই ADMIN_USER_ID বদলাবে।

    select id, username from drift.users where username = 'YOUR_USERNAME';
    select category_name, count(*) from drift.videos group by category_name;

## ৭। Vercel ও QA

Existing project → Settings → Root Directory frontend, Framework Vite, Build npm run build, Output dist। Preview Environment-এ VITE_API_BASE_URL হবে নতুন Render HTTPS origin, শেষে /api নয়। Redeploy preview। Render CORS_ORIGINS-এ বর্তমান origin-এর পর comma দিয়ে actual preview origin যোগ করো। শেষে slash দিও না। Vercel-এ কোনো database বা storage secret দেবে না।

Explore → Portrait, ভিডিও playback, signup, consent, skip, save, history, logout ও /admin যাচাই করো। Missing provider labels থাকলে preview লেখা থাকবে। এই UI পরীক্ষা বাস্তব গবেষণার ফল নয়। গবেষণার test set লাগবে না। Staging-এর trial activity গবেষণায় মেশাবে না। আলাদা পরিষ্কার production database, verified backup ও privacy review ছাড়া public research enrolment শুরু কোরো না। প্রস্তুত হলে Production environment-এ API URL ঠিক করে main deploy করো। আগের service-এর auto-deploy setting দেখে নাও। সমস্যা হলে আগের frontend ও API pair-এ ফিরে যাও।

## সীমা ও যাচাই

Storage capacity আর monthly bandwidth আলাদা। Supabase dashboard-এর Usage নজরে রাখো। Session pooler-এ SQLAlchemy pool ৩টি এবং সর্বোচ্চ ২টি অতিরিক্ত connection ব্যবহার করে প্রতি process-এ। TLS চালু থাকে। Default postgres role শক্তিশালী, তাই database password শুধুমাত্র backend secret-এ রাখবে। Public research চালুর আগে least-privilege runtime role, recovery, retention ও security review প্রয়োজন।

স্থানীয়ভাবে PostgreSQL-এ schema permission, migration ও catalog পুনঃস্থাপন পরীক্ষা করা হয়েছে। সব ২,০৮১টি ফাইলের local checksum মিলেছে। Supabase network, live storage ও Render deployment এখনও real account দিয়ে পরীক্ষা করা হয়নি।

- https://supabase.com/docs/guides/database/connecting-to-postgres
- https://supabase.com/docs/guides/storage/s3/authentication
- https://supabase.com/docs/guides/storage/serving/downloads
- https://supabase.com/pricing
