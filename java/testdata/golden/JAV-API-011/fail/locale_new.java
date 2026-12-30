// java-kind: library

package com.example;

import java.util.Locale;

public class LocaleNew {
    public String run(String name, int count) {
        return String.format(new Locale("en"), "user " + name, count);
    }
}
