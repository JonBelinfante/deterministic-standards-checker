// java-kind: library

package com.example;

import java.util.ArrayList;
import java.util.List;

public class AnonymousSubclass {
    private static final List<String> NAMES = new ArrayList<String>() {{
        add("a");
    }};
}
