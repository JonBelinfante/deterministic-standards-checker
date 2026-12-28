// java-kind: library

package com.example;

import java.text.SimpleDateFormat;

public class StaticFinalType {
    private static final SimpleDateFormat FORMAT = createFormat();

    private static SimpleDateFormat createFormat() {
        return new SimpleDateFormat("yyyy-MM-dd");
    }
}
