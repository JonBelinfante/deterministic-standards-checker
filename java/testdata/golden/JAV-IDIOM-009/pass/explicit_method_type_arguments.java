// java-kind: library

package com.example;

import java.util.ArrayList;
import java.util.List;

public class ExplicitMethodTypeArguments {
    List<String> copied(List<String> items) {
        List<String> names = new ArrayList<>();
        for (String item : items) {
            names.<String>add(item);
        }
        return names;
    }
}
