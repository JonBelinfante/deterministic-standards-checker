// java-kind: library

package com.example;

import java.util.Locale;

public class LocaleForLanguageTag {
    public String run(String name, int count) {
        return String.format(Locale.forLanguageTag("en"), "user " + name, count);
    }
}
