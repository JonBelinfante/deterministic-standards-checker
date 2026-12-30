// java-kind: library

package com.example;

import java.util.Locale;

public class NoReceiverCalls {
    public String run() {
        helper();
        return toLowerCase(Locale.ROOT);
    }

    private void helper() {
    }

    private String toLowerCase(Locale locale) {
        return locale.toString();
    }
}
