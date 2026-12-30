// java-kind: library

package com.example;

import com.example.util.ArrayList;
import java.util.List;

public class OtherPackage {
    private static final List<String> NAMES = new ArrayList<>();
    private static final List<String> OTHER = new com.example.util.LinkedList<>();
}
