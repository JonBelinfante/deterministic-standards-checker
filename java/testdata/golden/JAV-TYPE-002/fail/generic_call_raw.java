// java-kind: library

package com.example;

import java.util.Collections;
import java.util.List;

public class GenericCallRaw {
    List<String> empty() {
        return Collections.<List>emptyList();
    }
}
