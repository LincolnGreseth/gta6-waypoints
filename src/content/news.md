---
title: "GTA 6 News: Labelled, Sourced and Dated"
description: "Every GTA 6 story we've covered, newest first. Each post is labelled Confirmed, Reported or Rumor, links to its sources and is dated. No leaks, ever."
layout: layouts/guide.njk
crumb: "News"
kicker: "GTA 6 news"
h1: "GTA 6 news"
lead: "Our GTA 6 news archive, newest first. Every post is labelled, sourced and dated. Now that the game is out, we keep our guides current instead of posting daily news."
updated: 2026-12-02
---
For what's current, see [everything confirmed about GTA 6](/everything-confirmed/#what-changed) and the latest patch on [GTA 6 crashes and fixes](/guides/troubleshooting/).

{%- if collections.news and collections.news.length %}
{%- set pins = [] %}
{%- for n in collections.newsHome %}{% if n.data.pinned %}{% set pins = (pins.push(n), pins) %}{% endif %}{% endfor %}
{%- if pins.length %}
<h2 id="launch-week">Launch week</h2>
<ul class="news-list news-list--pinned">
  {%- for n in pins %}
  <li><time datetime="{{ n.date | isoDate }}">{{ n.date | readableDate }}</time> <a href="{{ n.url }}">{{ n.data.title }}</a> {% if n.data.status %}{% badge n.data.status %}{% endif %}</li>
  {%- endfor %}
</ul>
{%- endif %}
{%- for g in collections.news | byMonth %}
<h2 id="{{ g.id }}">{{ g.label }}</h2>
<ul class="news-list">
  {%- for n in g.posts %}
  <li><time datetime="{{ n.date | isoDate }}">{{ n.date | readableDate }}</time> <a href="{{ n.url }}">{{ n.data.title }}</a> {% if n.data.status %}{% badge n.data.status %}{% endif %}</li>
  {%- endfor %}
</ul>
{%- endfor %}
{%- else %}
<p>No news posts yet. Until the first one, <a href="/everything-confirmed/">everything confirmed about Grand Theft Auto VI</a> has every official fact with its source.</p>
{%- endif %}

Want the full picture in one place? [Everything confirmed about Grand Theft Auto VI](/everything-confirmed/) collects every official fact with its source.
