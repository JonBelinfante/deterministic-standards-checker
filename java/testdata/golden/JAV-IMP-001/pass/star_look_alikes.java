// java-kind: library

package com.example;

import java.util.List; // by name, not .*

public class StarLookAlikes {
    private List<String> names;
    private String pattern = "java.util.*";

    int computeArea(int width, int height) {
        return width * height;
    }
}
