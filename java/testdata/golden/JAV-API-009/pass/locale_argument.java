// java-kind: library

package com.example;

import java.util.Locale;

public class LocaleArgument {
    public String run(String text, Locale locale) {
        String first = text.toLowerCase(Locale.ROOT);
        String second = text.toUpperCase(Locale.ROOT);
        String third = text.toLowerCase(Locale.getDefault());
        String fourth = text.toUpperCase(locale);
        return first + second + third + fourth + "Hello".toUpperCase(Locale.ROOT);
    }
}
