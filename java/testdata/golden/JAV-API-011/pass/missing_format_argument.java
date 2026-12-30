// java-kind: library

package com.example;

import java.util.Locale;

public class MissingFormatArgument {
    public String run() {
        String first = String.format();
        String second = String.format(Locale.ROOT);
        return first + second;
    }
}
