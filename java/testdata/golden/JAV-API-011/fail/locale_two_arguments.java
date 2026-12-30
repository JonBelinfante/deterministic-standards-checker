// java-kind: library

package com.example;

import java.util.Locale;

public class LocaleTwoArguments {
    public String run(String name) {
        return String.format(Locale.ROOT, "user " + name);
    }
}
