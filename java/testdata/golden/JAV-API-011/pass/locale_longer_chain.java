// java-kind: library

package com.example;

import java.util.Locale;

public class LocaleLongerChain {
    public String run(String name) {
        return String.format(Locale.FOO.BAR, "x" + name);
    }
}
