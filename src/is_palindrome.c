int is_palindrome(const char *s) {
    const char *e = s;
    while (*e) e++;
    if (e == s) return 1;
    const char *i = s, *j = e - 1;
    while (i < j) {
        if (*i != *j) return 0;
        i++;
        j--;
    }
    return 1;
}
