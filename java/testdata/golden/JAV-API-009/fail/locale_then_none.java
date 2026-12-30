// java-kind: library

package com.example;

import java.util.Locale;

public class LocaleThenNone {
    public String run(String text) {
        return text.toLowerCase(Locale.ROOT).toUpperCase();
    }
}
