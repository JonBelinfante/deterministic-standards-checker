// java-kind: library

package com.example;

import java.util.ArrayList;
import java.util.List;

public class OtherMethodCall {
    List<String> words(List<String> items) {
        List<String> names = new ArrayList<>();
        for (String item : items) {
            names.addAll(split(item));
        }
        return names;
    }
}
