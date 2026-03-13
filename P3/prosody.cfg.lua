admins = { "admin@localhost" }

-- 🔥 IMPORTANT : augmenter la taille des stanzas
limits = {
    c2s_stanza_size = 1024 * 1024 * 10;  -- 10 MB
    s2s_stanza_size = 1024 * 1024 * 10;  -- 10 MB
}

max_stanza_size = 1024 * 1024 * 10 -- 10 MB

modules_enabled = {
    "roster";
    "saslauth";
    "tls";
    "dialback";
    "disco";
    "posix";
    "admin_shell";
}

modules_disabled = {
    "s2s";
}

allow_registration = true
c2s_require_encryption = false
authentication = "internal_plain"

VirtualHost "localhost"
