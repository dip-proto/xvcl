// @scope: recv
// @suite: less common ways to write statements
sub test_statement_forms {
    testing.call_subroutine("vcl_recv");

    assert.equal(req.http.X-Slashes, "a/b");
    assert.equal(req.http.X-Block, "both lines");
    assert.equal(req.http.X-Inside, "a;b");
    assert.equal(req.http.X-Describe, "x:-3");
    assert.equal(req.http.X-Seven, "seven");
    assert.equal(req.http.X-Small, "yes");
    assert.equal(req.http.X-Big, "no");
    assert.equal(req.http.X-Swap, "rl");
    assert.equal(req.http.X-Early, "first");
    assert.equal(req.http.X-Floor, "4");
    assert.equal(req.http.X-Quoted, "<q>");
    assert.equal(req.http.X-Negated, "-4");
    assert.equal(req.http.X-Half, "3");
    assert.equal(req.http.X-First, "8");
    assert.equal(req.http.X-Limit, "2");
    assert.equal(req.http.X-Second-1, "b");
}
