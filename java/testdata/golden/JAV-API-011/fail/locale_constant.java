// java-kind: library

package com.example;

import java.util.Locale;

public class LocaleConstant {
    public String run(String name, int count) {
        return String.format(Locale.ROOT, "user " + name, count);
    }
}
