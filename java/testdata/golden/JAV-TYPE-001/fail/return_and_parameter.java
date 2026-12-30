// java-kind: library

package com.example;

import java.util.ArrayList;

public class ReturnAndParameter {
    ArrayList<String> copy(ArrayList<String> source) {
        return new ArrayList<>(source);
    }
}
