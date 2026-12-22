// Test: Template expressions in #let directives


sub vcl_recv {
    declare local var.item0 STRING;
    set var.item0 = "item-0";
    set req.http.X-Item-0 = var.item0;
    declare local var.item1 STRING;
    set var.item1 = "item-1";
    set req.http.X-Item-1 = var.item1;

    // Macros expand first, so their placeholders are filled in too
    declare local var.area INTEGER;
    set var.area = 9;
}

declare local var.small STRING;
set var.small = "1e-05";
declare local var.kept STRING;
set var.kept = "a"; set req.http.X = "b";

// The delimiters of this string come from templates, so its text isn't a call
synthetic {"
see cache_ttl()
"};

// Function: cache_ttl
//@recv, hash, hit, miss, pass, fetch, error, deliver, log
sub cache_ttl {

  declare local var.return_value STRING;

    set var.return_value = "60";
    set req.http.X-Func-cache_ttl-Return = var.return_value;
    return;
}
