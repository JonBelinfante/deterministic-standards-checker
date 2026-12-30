// java-kind: library

package com.example;

import java.io.Serializable;

public class UidAsMethod implements Serializable {
    long serialVersionUID() {
        return 1L;
    }
}
