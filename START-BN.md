> Phase 18.4.1 • For Supabase use Supabase-18.4.1-BN.md. It replaces the earlier cloud instructions below.

# Drift • Phase 18.3

## কীভাবে চালাবে

পূর্ণ ZIP-টি সম্পূর্ণ Extract করো। README.md-তে দেওয়া দুইটি terminal-এর command অনুসরণ করো। Python 3.12, Node 22 ও FFmpeg লাগবে। http://localhost:5173/feed খুললে নতুন ওয়েবসাইট দেখবে। Catalog.html শুধু পুরোনো offline viewer। সেখানে নতুন ওয়েবসাইটের সুবিধাগুলো নেই।

## ব্যবহার

- Discover থেকে সাইন ইন ছাড়াই দেখো। Profile থেকে account খুলে পছন্দের বিষয় বেছে নাও।
- My mix-এ নির্বাচিত বিষয় আর Following-এ অনুসরণ করা নির্মাতাদের ভিডিও দেখাবে। For you-তে গবেষণার আগের পদ্ধতি কাজ করে।
- ভিডিওতে চাপলে pause বা play হয়। ওপরের দিকে swipe করলে Next হয়। Skip বোতাম স্পষ্ট skip পাঠায়। Fit দিয়ে সম্পূর্ণ frame দেখো। ক্লিপগুলো শব্দবিহীন।
- For you-তে Next, Skip বা ভিডিও শেষ হলে দেখা সময় সংরক্ষণ হয়। মাঝপথে tab বন্ধ করলে অসমাপ্ত play হারাতে পারে। Explore, Saved, Following ও My mix-এ preview চালালে গবেষণার history পরিবর্তন হয় না।
- Insights-এ নিজের সাম্প্রতিক activity এবং সাতটি পদ্ধতির তুলনা আছে। Static validation ফল আলাদা অংশে থাকে। প্রয়োজনীয় বাস্তব history বা feedback অনুপস্থিত থাকলে preview লেখা থাকবে।

## GitHub

Phase18.3-Source.zip থেকে extract করা backend, frontend, sourcing, .gitignore ও সহায়ক ফাইলগুলো আলাদা branch-এ রাখো। ZIP নিজে commit কোরো না। পুরোনো repository-তে থাকলে আগে diff দেখে মিলিয়ে নাও। পুরোনো .env বা database বদলাবে না। .gitignore আগে track করা ফাইল বাদ দেয় না। git status ও staged diff দেখে media, database বা secret নেই নিশ্চিত হও। Source ZIP-তে ১,০০০টি MP4 আর JPG নেই। স্থানীয়ভাবে চালাতে পূর্ণ ZIP ব্যবহার করো অথবা Phase 18.3-এর পূর্ণ ZIP থেকে backend/starter-এর MP4, JPG ও portrait ফোল্ডার কপি করো। Public deployment-এর আগে README-র cloud ও rights অংশ দেখো।

## নতুন ফিচার

Explore-এ Portrait বেছে নিলে উন্নত সংস্করণগুলো দেখবে। ডেটা সেভার চালু থাকলে ছোট ফাইল চলতে পারে। For you প্রথমবার খোলার সময় history রাখার অনুমতি চাইবে। Profile থেকে পরে বন্ধ করা যাবে। পুরোনো তথ্য নিজে থেকে মুছে যাবে না। অ্যাডমিনের জন্য /admin। সেটআপ ও deploy করার আগে RELEASE.md দেখো। এই ZIP স্থানীয়ভাবে যাচাই করা হয়েছে। লাইভ সাইটে এখনও প্রকাশ করা হয়নি।
