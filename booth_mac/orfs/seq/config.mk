# Project #3 ORFS config (made from the ORFS gcd example)
export DESIGN_NAME = booth_mac_seq
export PLATFORM    = nangate45

# all RTL files in ../../rtl
export VERILOG_FILES = $(sort $(wildcard $(dir $(DESIGN_CONFIG))../../rtl/*.v))
export SDC_FILE      = $(dir $(DESIGN_CONFIG))constraint.sdc

# keep YOUR adders
export ADDER_MAP_FILE :=
# required: do not remove
export ABC_AREA = 1

export CORE_UTILIZATION = 40
export PLACE_DENSITY_LB_ADDON = 0.20
export TNS_END_PERCENT = 100
# Keep this file the same in every step. Change only clk_period in constraint.sdc.
