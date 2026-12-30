// java-kind: library

package com.example;

import java.util.ArrayList;
import java.util.List;

public class InnerClassCreation {
    List<String> copied(List<String> items) {
        List<String> names = new ArrayList<String>.Inner<>();
        for (String item : items) {
            names.add(item);
        }
        return names;
    }
}
