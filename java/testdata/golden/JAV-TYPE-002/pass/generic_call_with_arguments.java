// java-kind: library

package com.example;

import java.util.Collections;
import java.util.List;

public class GenericCallWithArguments {
    List<List<String>> empty() {
        return Collections.<List<String>>emptyList();
    }
}
