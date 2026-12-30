// java-kind: library

package com.example;

import java.util.ArrayList;
import java.util.List;

public class ChainedCallBody {
    List<String> copied(List<String> items) {
        List<String> names = new ArrayList<>();
        for (String item : items) {
            names.add(item).toString();
        }
        return names;
    }
}
