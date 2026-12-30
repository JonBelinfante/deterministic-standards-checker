// java-kind: library

package com.example;

import java.util.Locale;

public class LiteralFormat {
    public String run(String name, int count) {
        String first = String.format("user %s", name);
        String second = String.format(Locale.ROOT, "user %s", name);
        return first + second + String.format("%d", count);
    }
}
