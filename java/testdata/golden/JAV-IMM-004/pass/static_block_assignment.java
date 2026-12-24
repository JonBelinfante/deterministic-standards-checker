// java-kind: library

package com.example;

import java.util.ArrayList;
import java.util.List;

public class StaticBlockAssignment {
    private static final List<String> NAMES;

    static {
        NAMES = new ArrayList<>();
    }
}
