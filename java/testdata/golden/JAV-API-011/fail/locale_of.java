// java-kind: library

package com.example;

import java.util.Locale;

public class LocaleOf {
    public String run(String name, int count) {
        return String.format(Locale.of("en"), "user " + name, count);
    }
}
