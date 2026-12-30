// java-kind: library

package com.example;

import java.util.ArrayList;
import java.util.List;

public class StaticField {
    private static final List<String> NAMES = new ArrayList<>();

    public static List<String> names() {
        return NAMES;
    }
}
