// java-kind: library

package com.example;

import java.util.Locale;

public class UnlistedLocaleForms {
    public String run(Locale locale, String name) {
        String first = String.format(locale, "a " + name);
        String second = String.format(Locale.getDefault(), "a " + name);
        return first + second;
    }
}
