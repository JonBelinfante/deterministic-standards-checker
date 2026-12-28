// java-kind: library

package com.example;

import java.util.Locale;

public class ValueInLaterArgument {
    public String run(String name) {
        String first = String.format("user %s", "a" + name);
        String second = String.format(Locale.ROOT, "user %s", "a" + name);
        return first + second;
    }
}
