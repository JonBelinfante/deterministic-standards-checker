// java-kind: library

package com.example;

import java.util.ArrayList;
import java.util.List;

public class CopyOfNew {
    private static final List<String> NAMES = List.copyOf(new ArrayList<>(List.of("a")));
}
