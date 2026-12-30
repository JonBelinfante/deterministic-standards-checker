// java-kind: library

package com.example;

import java.util.ArrayList;
import java.util.List;

public class ColonCase {
    void pick(int mode, List<String> items) {
        switch (mode) {
            case 1:
                List<String> names = new ArrayList<>();
                for (String item : items) {
                    names.add(item);
                }
                break;
            default:
                break;
        }
    }
}
