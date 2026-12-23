SIM ?= icarus
TOPLEVEL_LANG = verilog
VERILOG_SOURCES = $(CURDIR)/rtl/ai01_dot16.sv
COCOTB_TOPLEVEL = ai01_dot16
COCOTB_TEST_MODULES = cocotb_dot16
COMPILE_ARGS += -g2012
export PYTHONPATH := $(CURDIR):$(CURDIR)/tests:$(PYTHONPATH)
include $(shell cocotb-config --makefiles)/Makefile.sim
