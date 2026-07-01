const form = document.querySelector("#postForm");
const posts = document.querySelector("#posts");
const status = document.querySelector("#status");
const resetForm = document.querySelector("#resetForm");

const fields = {
  id: document.querySelector("#postId"),
  title: document.querySelector("#title"),
  excerpt: document.querySelector("#excerpt"),
  tags: document.querySelector("#tags"),
  content: document.querySelector("#content"),
};

async function request(path, options = {}) {
  const response = await fetch(path, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  if (!response.ok) {
    const detail = await response.json().catch(() => ({}));
    throw new Error(detail.detail || "Request failed");
  }
  if (response.status === 204) return null;
  return response.json();
}

function payload() {
  return {
    title: fields.title.value.trim(),
    excerpt: fields.excerpt.value.trim(),
    tags: fields.tags.value.trim(),
    content: fields.content.value.trim(),
  };
}

function fillForm(post) {
  fields.id.value = post.id;
  fields.title.value = post.title;
  fields.excerpt.value = post.excerpt;
  fields.tags.value = post.tags;
  fields.content.value = post.content;
  status.textContent = `Editing post #${post.id}.`;
}

function clearForm() {
  form.reset();
  fields.id.value = "";
  status.textContent = "";
}

async function loadPosts() {
  const data = await request("/api/posts");
  posts.innerHTML = "";
  if (!data.posts.length) {
    posts.innerHTML = `<article class="empty">No posts yet. The CMS is waiting politely.</article>`;
    return;
  }
  data.posts.forEach((post) => {
    const card = document.createElement("article");
    card.className = "post-card";
    card.innerHTML = `
      <p class="meta">${post.tags || "untagged"}</p>
      <h2>${post.title}</h2>
      <p>${post.excerpt}</p>
      <div class="card-actions">
        <button data-action="edit">Edit</button>
        <button data-action="delete">Delete</button>
      </div>
    `;
    card.querySelector('[data-action="edit"]').addEventListener("click", () => fillForm(post));
    card.querySelector('[data-action="delete"]').addEventListener("click", async () => {
      await request(`/api/posts/${post.id}`, { method: "DELETE" });
      status.textContent = "Post deleted.";
      await loadPosts();
    });
    posts.append(card);
  });
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  try {
    if (fields.id.value) {
      await request(`/api/posts/${fields.id.value}`, { method: "PUT", body: JSON.stringify(payload()) });
      status.textContent = "Post updated.";
    } else {
      await request("/api/posts", { method: "POST", body: JSON.stringify(payload()) });
      status.textContent = "Post created.";
    }
    clearForm();
    await loadPosts();
  } catch (error) {
    status.textContent = error.message;
  }
});

resetForm.addEventListener("click", clearForm);
loadPosts().catch((error) => (status.textContent = error.message));
